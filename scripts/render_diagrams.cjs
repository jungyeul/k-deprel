/* Render static, self-contained SVGs with the brat engine used by UD. */
const fs = require('node:fs');
const path = require('node:path');
const http = require('node:http');
const {chromium} = require(process.env.UD_PLAYWRIGHT_MODULE || 'playwright');

const [input, rendererDirectory, outputDirectory] = process.argv.slice(2);
if (!input || !rendererDirectory || !outputDirectory) {
  throw new Error('Usage: node scripts/render_diagrams.cjs graphs.json renderer-directory output-directory');
}
const root = path.resolve(rendererDirectory);
const graphs = JSON.parse(fs.readFileSync(input, 'utf8'));
const libraries = [
  'ext/jquery.min.js', 'ext/jquery.svg.min.js', 'ext/jquery.svgdom.min.js',
  'brat/configuration.js', 'brat/dispatcher.js', 'brat/util.js',
  'brat/annotation_log.js', 'ext/webfont.js', 'brat/url_monitor.js',
  'brat/visualizer.js', 'local/config.js',
];
const pageSource = '<!doctype html><meta charset="utf-8"><link rel="icon" href="data:,">' +
  '<link rel="stylesheet" href="/static/css/style-vis.css">' +
  '<style>body{margin:0}.drawing{margin:0}.drawing svg{border:0}</style>' +
  libraries.map(file => '<script src="/static/lib/' + file + '"></script>').join('');
const server = http.createServer((request, response) => {
  const url = new URL(request.url, 'http://localhost');
  if (url.pathname === '/') {
    response.writeHead(200, {'Content-Type':'text/html; charset=utf-8'}).end(pageSource);
    return;
  }
  const file = path.resolve(root, '.' + decodeURIComponent(url.pathname));
  if (!file.startsWith(root + path.sep)) { response.writeHead(403).end(); return; }
  const mime = {'.js':'text/javascript', '.css':'text/css', '.ttf':'font/ttf'};
  try {
    response.writeHead(200, {'Content-Type':mime[path.extname(file)] || 'application/octet-stream'});
    response.end(fs.readFileSync(file));
  } catch { response.writeHead(404).end(); }
});

async function main() {
  await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
  const options = {headless:true};
  if (process.env.UD_BROWSER_EXECUTABLE) options.executablePath = process.env.UD_BROWSER_EXECUTABLE;
  else if (fs.existsSync(chromium.executablePath())) options.executablePath = chromium.executablePath();
  else if (fs.existsSync('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome')) {
    options.executablePath = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
  }
  const browser = await chromium.launch(options);
  try {
    const page = await browser.newPage({viewport:{width:2600,height:1000}});
    const errors = [];
    page.on('pageerror', error => errors.push(String(error)));
    await page.goto('http://127.0.0.1:' + server.address().port + '/');
    const stylesheet = fs.readFileSync(path.join(root, 'static/css/style-vis.css'), 'utf8')
      .replace(/@font-face\s*\{[\s\S]*?\}/g, '') +
      '\nsvg{border:0;background:white} text{font-family:"Liberation Sans",Arial,"Apple SD Gothic Neo","Noto Sans KR","Malgun Gothic",sans-serif}' +
      '\n.span text,.arcs text{font-family:"PT Sans Caption",Arial,"Apple SD Gothic Neo","Noto Sans KR","Malgun Gothic",sans-serif}';
    fs.mkdirSync(outputDirectory, {recursive:true});
    const metrics = [];
    for (const graph of graphs) {
      const svg = await page.evaluate(async ({graph, stylesheet}) => {
        document.querySelectorAll('.drawing').forEach(node => node.remove());
        const container = document.createElement('div');
        container.id = 'drawing-' + graph.id;
        container.className = 'drawing';
        document.body.appendChild(container);
        container.style.width = '2500px';
        await new Promise((resolve, reject) => {
          const timeout = setTimeout(() => reject(new Error('Rendering timeout: ' + graph.id)), 20000);
          const dispatcher = new Dispatcher();
          dispatcher.on('doneRendering', () => {clearTimeout(timeout); resolve();});
          Util.embed(container.id, Config.bratCollData, graph.data,
            ['/static/static/fonts/PT_Sans-Caption-Web-Regular.ttf',
             '/static/static/fonts/Liberation_Sans-Regular.ttf'], dispatcher, {sentNumMargin:0});
        });
        await new Promise(resolve => requestAnimationFrame(resolve));
        const element = container.querySelector('svg');
        if (!element) throw new Error('No SVG: ' + graph.id);
        if (graph.data.relations.length && !element.querySelector('.arcs path')) {
          throw new Error('Missing arcs: ' + graph.id);
        }
        const origin = element.getBoundingClientRect();
        const boxes = [...element.querySelectorAll('text,.arcs path,.spans rect')]
          .filter(node => !node.closest('defs'))
          .map(node => node.getBoundingClientRect())
          .filter(box => box.width > 0 && box.height > 0);
        if (!boxes.length) throw new Error('Empty drawing: ' + graph.id);
        const x = Math.floor(Math.min(...boxes.map(b => b.left)) - origin.left - 12);
        const y = Math.floor(Math.min(...boxes.map(b => b.top)) - origin.top - 12);
        const width = Math.ceil(Math.max(...boxes.map(b => b.right)) - origin.left - x + 12);
        const height = Math.ceil(Math.max(...boxes.map(b => b.bottom)) - origin.top - y + 12);
        element.setAttribute('xmlns', 'http://www.w3.org/2000/svg');
        element.setAttribute('xmlns:xlink', 'http://www.w3.org/1999/xlink');
        element.setAttribute('viewBox', [x,y,width,height].join(' '));
        element.setAttribute('width', String(Math.ceil(width * 1.35)));
        element.setAttribute('height', String(Math.ceil(height * 1.35)));
        element.setAttribute('style', 'width:100%;height:100%;background:white');
        element.setAttribute('role', 'img');
        element.setAttribute('aria-labelledby', 'title description');
        element.setAttribute('data-example', graph.id);
        element.setAttribute('data-edge-count', String(graph.data.relations.length));
        const make = (name, id, text) => {
          const child = document.createElementNS('http://www.w3.org/2000/svg', name);
          if (id) child.id = id;
          child.textContent = text;
          element.insertBefore(child, element.firstChild);
        };
        // Metadata and arc IDs preserve the actual corpus indices; brat only lays them out.
        element.setAttribute('data-graph-sha256', graph.fingerprint);
        for (const edge of graph.edges) {
          const from = graph.entity_ids[String(edge.head_id)], to = graph.entity_ids[String(edge.dependent_id)];
          const arc = [...element.querySelectorAll('g.arcs > g')].find(n => n.getAttribute('data-from') === from && n.getAttribute('data-to') === to);
          if (!arc) throw new Error('Missing source arc: ' + graph.id + ' ' + from + ' ' + to);
          arc.setAttribute('class', 'edge');
          arc.setAttribute('data-dependent', String(edge.dependent_id));
          arc.setAttribute('data-head', String(edge.head_id));
          arc.setAttribute('data-relation', edge.relation);
        }
        make('metadata', '', JSON.stringify({source_sent_id:graph.source_sent_id, displayed_token_range:graph.displayed_token_range, tokens:graph.tokens, edges:graph.edges}));
        make('style', '', stylesheet);
        make('desc', 'description', graph.edges.map(e => e.relation + ': ' + e.head + ' → ' + e.dependent).join('; '));
        make('title', 'title', graph.sentence);
        return {xml:new XMLSerializer().serializeToString(element).replace(/[ \t]+$/gm, ''), width, height};
      }, {graph, stylesheet});
      if (errors.length) throw new Error(errors.join('\n'));
      const file = path.join(outputDirectory, graph.id + '.svg');
      fs.writeFileSync(file, '<?xml version="1.0" encoding="UTF-8"?>\n' + svg.xml + '\n');
      metrics.push({id:graph.id,width:svg.width,height:svg.height,edges:graph.data.relations.length});
      if (metrics.length % 40 === 0) console.log('Rendered ' + metrics.length + '/' + graphs.length);
    }
    fs.writeFileSync(path.join(path.dirname(input), 'render-metrics.json'), JSON.stringify(metrics,null,2) + '\n');
    console.log('Rendered all ' + metrics.length + ' examples.');
  } finally {await browser.close();}
}

main().catch(error => {console.error(error.stack);process.exitCode=1;}).finally(() => server.close());
