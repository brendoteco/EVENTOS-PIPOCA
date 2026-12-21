/* Teste do Eventos Pipoca (node tests/teste.js, precisa do jsdom).
   Confere: pagina abre sem erro, contagens, filtros sem/com autorizacao,
   mes inteiro, busca sem acento, botoes WhatsApp/ligar/mapa e limpar filtros. */
const fs = require('fs');
const path = require('path');
let JSDOM;
try { ({ JSDOM } = require('jsdom')); }
catch (e) { console.error('Instale o jsdom pra rodar: npm i jsdom'); process.exit(2); }

const raiz = path.join(__dirname, '..');
const html = fs.readFileSync(path.join(raiz, 'index.html'), 'utf8');
const eventosJson = JSON.parse(fs.readFileSync(path.join(raiz, 'eventos.json'), 'utf8'));

let falhas = 0;
const ok = (cond, nome) => { console.log((cond ? '✅' : '❌') + ' ' + nome); if (!cond) falhas++; };

const dom = new JSDOM(html, {
  url: 'https://brendoteco.github.io/EVENTOS-PIPOCA/',
  runScripts: 'dangerously',
  pretendToBeVisual: true,
  beforeParse(window) {
    window.fetch = (url) => {
      if (String(url).includes('eventos.json'))
        return Promise.resolve({ ok: true, json: () => Promise.resolve(eventosJson) });
      return Promise.resolve({ ok: true, json: () => Promise.resolve(null) });
    };
    window.scrollTo = () => {};
    window.HTMLElement.prototype.scrollIntoView = () => {};
  }
});
const { window } = dom;
const doc = window.document;
const cards = () => [...doc.querySelectorAll('#lista .card')];

setTimeout(() => {
  const total = cards().length;
  ok(total >= 18, 'lista abre com eventos (' + total + ')');
  ok(doc.querySelectorAll('#stats .stat').length === 4, 'painel com 4 numeros');
  ok(doc.querySelector('#stats').textContent.includes('sem autorização'), 'painel mostra sem autorizacao');

  // Sem autorizacao x so com autorizacao somam o total
  doc.querySelector('[data-acesso="livre"]').click();
  const livres = cards().length;
  ok(livres > 0 && cards().every(c => c.classList.contains('livre')), 'botao SEM AUTORIZACAO filtra (' + livres + ')');
  doc.querySelector('[data-acesso="autorizacao"]').click();
  const fechados = cards().length;
  ok(fechados > 0 && cards().every(c => c.classList.contains('autorizacao')), 'botao SO COM AUTORIZACAO filtra (' + fechados + ')');
  ok(livres + fechados === total, 'livres + fechados = total (' + livres + '+' + fechados + '=' + total + ')');

  // Limpar filtros volta tudo
  doc.querySelector('#btnLimpar').click();
  ok(cards().length === total, 'limpar filtros volta a lista inteira');

  // Mes inteiro (janeiro/2027 tem eventos)
  const chipJan = [...doc.querySelectorAll('#meses .chip')].find(c => c.dataset.mes === '2027-01');
  ok(!!chipJan, 'chip janeiro/2027 existe');
  if (chipJan) {
    chipJan.click();
    ok(cards().length > 0, 'janeiro/2027 mostra eventos (' + cards().length + ')');
    ok(doc.querySelector('#resumo').textContent.includes('janeiro/2027'), 'resumo diz o mes escolhido');
  }
  doc.querySelector('#btnLimpar').click();

  // Busca sem acento
  const q = doc.querySelector('#q');
  q.value = 'luziania';
  q.dispatchEvent(new window.Event('input', { bubbles: true }));
  ok(cards().length > 0 && cards().every(c => c.textContent.toLowerCase().includes('luzi')),
    'busca "luziania" sem acento acha Luziânia (' + cards().length + ')');
  doc.querySelector('#btnLimpar').click();

  // Botoes de acao
  const hrefs = [...doc.querySelectorAll('#lista a.btn')].map(a => a.getAttribute('href') || '');
  ok(hrefs.some(h => h.startsWith('https://wa.me/55')), 'botao WhatsApp com numero');
  ok(hrefs.some(h => h.startsWith('tel:+55')), 'botao Ligar');
  ok(hrefs.some(h => h.includes('google.com/maps/dir')), 'botao Rota no mapa');
  ok(hrefs.some(h => h.includes('waze.com/ul')), 'botao Waze');
  ok(doc.querySelectorAll('[data-acao="agenda"]').length === total, 'botao agenda em todos os cards');
  ok(doc.querySelectorAll('[data-acao="compartilhar"]').length === total, 'botao compartilhar em todos os cards');
  ok(!doc.querySelector('#lista [onclick]'), 'sem onclick inline nos cards');

  // QR + manifest + icone
  ok(!!doc.querySelector('img[src="qr-eventos.png"]'), 'QR na pagina');
  ok(!!doc.querySelector('link[rel="manifest"]'), 'manifest ligado');
  const manifest = JSON.parse(fs.readFileSync(path.join(raiz, 'manifest.webmanifest'), 'utf8'));
  ok(manifest.icons.some(i => i.sizes === '512x512'), 'manifest com icone 512');

  console.log(falhas ? '\n❌ ' + falhas + ' falha(s)' : '\n✅ TODOS OS TESTES PASSARAM');
  process.exit(falhas ? 1 : 0);
}, 300);
