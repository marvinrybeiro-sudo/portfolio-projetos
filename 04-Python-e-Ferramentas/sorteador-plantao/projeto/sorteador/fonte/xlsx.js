/* Leitura e escrita de .xlsx sem biblioteca externa (funciona offline).
   Escrita: ZIP sem compressão + XML do Office. Leitura: ZIP com DecompressionStream (Edge/Chrome). */
const Xlsx = (() => {
  /* ---------- ZIP ---------- */
  const CRC = (() => { const t = new Uint32Array(256); for (let n = 0; n < 256; n++) { let c = n; for (let k = 0; k < 8; k++) c = c & 1 ? 0xEDB88320 ^ (c >>> 1) : c >>> 1; t[n] = c >>> 0; } return t; })();
  const crc32 = u => { let c = 0xFFFFFFFF; for (let i = 0; i < u.length; i++) c = CRC[(c ^ u[i]) & 0xFF] ^ (c >>> 8); return (c ^ 0xFFFFFFFF) >>> 0; };
  const enc = new TextEncoder();

  function zip(arquivos) {
    const partes = [], central = []; let off = 0;
    for (const a of arquivos) {
      const nome = enc.encode(a.nome), dados = typeof a.dados === 'string' ? enc.encode(a.dados) : a.dados;
      const crc = crc32(dados);
      const h = new DataView(new ArrayBuffer(30));
      h.setUint32(0, 0x04034b50, true); h.setUint16(4, 20, true); h.setUint16(6, 0x0800, true); h.setUint16(8, 0, true);
      h.setUint16(10, 0, true); h.setUint16(12, 33, true); h.setUint32(14, crc, true);
      h.setUint32(18, dados.length, true); h.setUint32(22, dados.length, true); h.setUint16(26, nome.length, true); h.setUint16(28, 0, true);
      partes.push(new Uint8Array(h.buffer), nome, dados);
      const c = new DataView(new ArrayBuffer(46));
      c.setUint32(0, 0x02014b50, true); c.setUint16(4, 20, true); c.setUint16(6, 20, true); c.setUint16(8, 0x0800, true); c.setUint16(10, 0, true);
      c.setUint16(12, 0, true); c.setUint16(14, 33, true); c.setUint32(16, crc, true); c.setUint32(20, dados.length, true); c.setUint32(24, dados.length, true);
      c.setUint16(28, nome.length, true); c.setUint32(42, off, true);
      central.push(new Uint8Array(c.buffer), nome);
      off += 30 + nome.length + dados.length;
    }
    const tamCentral = central.reduce((s, u) => s + u.length, 0);
    const e = new DataView(new ArrayBuffer(22));
    e.setUint32(0, 0x06054b50, true); e.setUint16(8, arquivos.length, true); e.setUint16(10, arquivos.length, true);
    e.setUint32(12, tamCentral, true); e.setUint32(16, off, true);
    return new Blob([...partes, ...central, new Uint8Array(e.buffer)], { type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' });
  }

  async function unzip(buf) {
    const u = new Uint8Array(buf), dv = new DataView(buf);
    let eocd = -1;
    for (let i = u.length - 22; i >= Math.max(0, u.length - 70000); i--) if (dv.getUint32(i, true) === 0x06054b50) { eocd = i; break; }
    if (eocd < 0) throw new Error('Arquivo não é um .xlsx válido');
    const n = dv.getUint16(eocd + 10, true); let p = dv.getUint32(eocd + 16, true);
    const dec = new TextDecoder(); const out = {};
    for (let k = 0; k < n; k++) {
      const met = dv.getUint16(p + 10, true), comp = dv.getUint32(p + 20, true);
      const ln = dv.getUint16(p + 28, true), le = dv.getUint16(p + 30, true), lc = dv.getUint16(p + 32, true), lo = dv.getUint32(p + 42, true);
      const nome = dec.decode(u.subarray(p + 46, p + 46 + ln));
      const ini = lo + 30 + dv.getUint16(lo + 26, true) + dv.getUint16(lo + 28, true);
      const bruto = u.subarray(ini, ini + comp);
      out[nome] = { met, bruto };
      p += 46 + ln + le + lc;
    }
    return {
      async texto(nome) {
        const f = out[nome]; if (!f) return null;
        if (f.met === 0) return dec.decode(f.bruto);
        const s = new Blob([f.bruto]).stream().pipeThrough(new DecompressionStream('deflate-raw'));
        return await new Response(s).text();
      }, nomes: Object.keys(out)
    };
  }

  /* ---------- Leitura de planilha ---------- */
  const colNum = s => { let n = 0; for (const ch of s) n = n * 26 + ch.charCodeAt(0) - 64; return n; };
  const colLetra = n => { let s = ''; while (n > 0) { const m = (n - 1) % 26; s = String.fromCharCode(65 + m) + s; n = Math.floor((n - 1) / 26); } return s; };
  const tag = (el, t) => Array.from(el.getElementsByTagNameNS('*', t));

  async function ler(arquivo) {
    const z = await unzip(await arquivo.arrayBuffer());
    const dp = new DOMParser(); const x = async n => { const t = await z.texto(n); return t ? dp.parseFromString(t, 'application/xml') : null; };
    const wb = await x('xl/workbook.xml'); const rels = await x('xl/_rels/workbook.xml.rels');
    const alvo = {}; tag(rels, 'Relationship').forEach(r => alvo[r.getAttribute('Id')] = r.getAttribute('Target'));
    const ss = await x('xl/sharedStrings.xml');
    const strings = ss ? tag(ss, 'si').map(si => tag(si, 't').map(t => t.textContent).join('')) : [];
    const st = await x('xl/styles.xml');
    const fills = [], xfs = [];
    if (st) {
      const fl = tag(st, 'fills')[0]; if (fl) tag(fl, 'fill').forEach(f => { const fg = tag(f, 'fgColor')[0]; const pf = tag(f, 'patternFill')[0]; fills.push(pf && pf.getAttribute('patternType') === 'solid' && fg ? (fg.getAttribute('rgb') || '').toUpperCase() : ''); });
      const cx = tag(st, 'cellXfs')[0]; if (cx) tag(cx, 'xf').forEach(f => xfs.push(fills[+f.getAttribute('fillId') || 0] || ''));
    }
    const abas = [];
    for (const s of tag(wb, 'sheet')) {
      const rid = s.getAttributeNS('http://schemas.openxmlformats.org/officeDocument/2006/relationships', 'id') || s.getAttribute('r:id');
      let caminho = alvo[rid] || ''; caminho = caminho.replace(/^\/?xl\//, ''); caminho = 'xl/' + caminho.replace(/^\//, '');
      const doc = await x(caminho); if (!doc) continue;
      const cel = new Map(); let maxR = 0, maxC = 0;
      for (const c of tag(doc, 'c')) {
        const ref = c.getAttribute('r'); const m = /^([A-Z]+)(\d+)$/.exec(ref || ''); if (!m) continue;
        const col = colNum(m[1]), lin = +m[2]; const t = c.getAttribute('t'); const vEl = tag(c, 'v')[0];
        let v = null;
        if (t === 's') v = vEl ? strings[+vEl.textContent] : null;
        else if (t === 'inlineStr') v = tag(c, 't').map(e => e.textContent).join('');
        else if (t === 'str' || t === 'e') v = vEl ? vEl.textContent : null;
        else if (t === 'b') v = vEl ? vEl.textContent === '1' : null;
        else if (vEl) v = Number(vEl.textContent);
        const fill = xfs[+c.getAttribute('s') || 0] || '';
        cel.set(lin + ',' + col, { v, fill }); maxR = Math.max(maxR, lin); maxC = Math.max(maxC, col);
      }
      abas.push({ nome: s.getAttribute('name'), cel, maxR, maxC, get: (r, c) => cel.get(r + ',' + c) || { v: null, fill: '' } });
    }
    return abas;
  }
  // número serial do Excel ou texto dd/mm/aaaa -> 'aaaa-mm-dd'
  function paraData(v) {
    if (v == null || v === '') return null;
    if (typeof v === 'number' && isFinite(v)) return new Date(Math.round((v - 25569) * 864e5)).toISOString().slice(0, 10);
    const s = String(v).trim(); let m;
    if ((m = /^(\d{4})-(\d{2})-(\d{2})/.exec(s))) return `${m[1]}-${m[2]}-${m[3]}`;
    if ((m = /^(\d{1,2})[\/.-](\d{1,2})[\/.-](\d{2,4})$/.exec(s))) { const y = m[3].length === 2 ? '20' + m[3] : m[3]; return `${y}-${m[2].padStart(2, '0')}-${m[1].padStart(2, '0')}`; }
    return null;
  }

  /* ---------- Escrita ---------- */
  const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  // Estilos: índice em cellXfs
  const S = { normal: 0, titulo: 1, cab: 2, rot: 3, rotFer: 4, rotProl: 5, nome: 6, x: 7, vazio: 8, total: 9, codigo: 10, texto: 11, xTroca: 12, saiu: 13, nota: 14, mes: 15, alerta: 16, ok: 17, textoNeg: 18, rotDias: 19 };
  const ESTILOS = `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
<fonts count="10">
<font><sz val="10"/><color rgb="FF221F1F"/><name val="Arial"/></font>
<font><b/><sz val="14"/><color rgb="FFFFFFFF"/><name val="Arial"/></font>
<font><b/><sz val="10"/><color rgb="FF163247"/><name val="Arial"/></font>
<font><sz val="9"/><color rgb="FF221F1F"/><name val="Arial"/></font>
<font><b/><sz val="9"/><color rgb="FFB83740"/><name val="Arial"/></font>
<font><sz val="8"/><color rgb="FF808284"/><name val="Arial"/></font>
<font><b/><sz val="10"/><color rgb="FFFFFFFF"/><name val="Arial"/></font>
<font><i/><sz val="9"/><color rgb="FF57585A"/><name val="Arial"/></font>
<font><sz val="10"/><color rgb="FFB83740"/><name val="Arial"/></font>
<font><b/><sz val="10"/><color rgb="FF221F1F"/><name val="Arial"/></font>
</fonts>
<fills count="9">
<fill><patternFill patternType="none"/></fill>
<fill><patternFill patternType="gray125"/></fill>
<fill><patternFill patternType="solid"><fgColor rgb="FF0057A5"/><bgColor indexed="64"/></patternFill></fill>
<fill><patternFill patternType="solid"><fgColor rgb="FFE6EEF6"/><bgColor indexed="64"/></patternFill></fill>
<fill><patternFill patternType="solid"><fgColor rgb="FFF5EBD9"/><bgColor indexed="64"/></patternFill></fill>
<fill><patternFill patternType="solid"><fgColor rgb="FF00B050"/><bgColor indexed="64"/></patternFill></fill>
<fill><patternFill patternType="solid"><fgColor rgb="FFFF0000"/><bgColor indexed="64"/></patternFill></fill>
<fill><patternFill patternType="solid"><fgColor rgb="FFF3F7F9"/><bgColor indexed="64"/></patternFill></fill>
<fill><patternFill patternType="solid"><fgColor rgb="FFDCEFE9"/><bgColor indexed="64"/></patternFill></fill>
</fills>
<borders count="2">
<border><left/><right/><top/><bottom/><diagonal/></border>
<border><left style="thin"><color rgb="FFBBBDBF"/></left><right style="thin"><color rgb="FFBBBDBF"/></right><top style="thin"><color rgb="FFBBBDBF"/></top><bottom style="thin"><color rgb="FFBBBDBF"/></bottom><diagonal/></border>
</borders>
<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>
<cellXfs count="20">
<xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>
<xf numFmtId="0" fontId="1" fillId="2" borderId="0" xfId="0" applyFont="1" applyFill="1"><alignment vertical="center"/></xf>
<xf numFmtId="0" fontId="2" fillId="3" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="center" vertical="center" wrapText="1"/></xf>
<xf numFmtId="0" fontId="3" fillId="3" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="center" vertical="center" textRotation="90"/></xf>
<xf numFmtId="0" fontId="3" fillId="4" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="center" vertical="center" textRotation="90"/></xf>
<xf numFmtId="0" fontId="4" fillId="4" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="center" vertical="center" textRotation="90"/></xf>
<xf numFmtId="0" fontId="0" fillId="0" borderId="1" xfId="0" applyBorder="1" applyAlignment="1"><alignment vertical="center"/></xf>
<xf numFmtId="0" fontId="9" fillId="0" borderId="1" xfId="0" applyFont="1" applyBorder="1" applyAlignment="1"><alignment horizontal="center" vertical="center"/></xf>
<xf numFmtId="0" fontId="0" fillId="0" borderId="1" xfId="0" applyBorder="1"/>
<xf numFmtId="0" fontId="9" fillId="7" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="center" vertical="center"/></xf>
<xf numFmtId="0" fontId="5" fillId="0" borderId="0" xfId="0" applyFont="1"/>
<xf numFmtId="0" fontId="0" fillId="0" borderId="1" xfId="0" applyBorder="1" applyAlignment="1"><alignment vertical="top" wrapText="1"/></xf>
<xf numFmtId="0" fontId="9" fillId="5" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="center" vertical="center"/></xf>
<xf numFmtId="0" fontId="0" fillId="6" borderId="1" xfId="0" applyFill="1" applyBorder="1"/>
<xf numFmtId="0" fontId="7" fillId="0" borderId="0" xfId="0" applyFont="1" applyAlignment="1"><alignment vertical="top" wrapText="1"/></xf>
<xf numFmtId="0" fontId="6" fillId="2" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="center" vertical="center"/></xf>
<xf numFmtId="0" fontId="8" fillId="0" borderId="1" xfId="0" applyFont="1" applyBorder="1" applyAlignment="1"><alignment vertical="top" wrapText="1"/></xf>
<xf numFmtId="0" fontId="0" fillId="8" borderId="1" xfId="0" applyFill="1" applyBorder="1" applyAlignment="1"><alignment vertical="top" wrapText="1"/></xf>
<xf numFmtId="0" fontId="9" fillId="0" borderId="1" xfId="0" applyFont="1" applyBorder="1" applyAlignment="1"><alignment vertical="top" wrapText="1"/></xf>
<xf numFmtId="0" fontId="5" fillId="0" borderId="1" xfId="0" applyFont="1" applyBorder="1" applyAlignment="1"><alignment horizontal="center" vertical="center"/></xf>
</cellXfs>
<cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles>
</styleSheet>`;

  function novaAba(nome) {
    const linhas = new Map();
    return {
      nome, linhas, mesclas: [], colunas: [], ocultas: new Set(), alturas: {}, congelar: null,
      set(r, c, v, s = 0, f = null) { if (!linhas.has(r)) linhas.set(r, new Map()); linhas.get(r).set(c, { v, s, f }); },
      mesclar(r1, c1, r2, c2) { this.mesclas.push(`${colLetra(c1)}${r1}:${colLetra(c2)}${r2}`); },
      largura(c1, c2, w) { this.colunas.push({ c1, c2, w }); }
    };
  }
  function xmlAba(a) {
    let x = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">';
    x += '<sheetViews><sheetView workbookViewId="0" showGridLines="0">';
    if (a.congelar) { const [r, c] = a.congelar; x += `<pane xSplit="${c - 1}" ySplit="${r - 1}" topLeftCell="${colLetra(c)}${r}" activePane="bottomRight" state="frozen"/>`; }
    x += '</sheetView></sheetViews><sheetFormatPr defaultRowHeight="15"/>';
    if (a.colunas.length) { x += '<cols>'; a.colunas.sort((p, q) => p.c1 - q.c1).forEach(c => x += `<col min="${c.c1}" max="${c.c2}" width="${c.w}" customWidth="1"/>`); x += '</cols>'; }
    x += '<sheetData>';
    [...a.linhas.keys()].sort((p, q) => p - q).forEach(r => {
      const cs = a.linhas.get(r);
      x += `<row r="${r}"${a.ocultas.has(r) ? ' hidden="1"' : ''}${a.alturas[r] ? ` ht="${a.alturas[r]}" customHeight="1"` : ''}>`;
      [...cs.keys()].sort((p, q) => p - q).forEach(c => {
        const { v, s, f } = cs.get(c); const ref = colLetra(c) + r;
        if (f) x += `<c r="${ref}" s="${s}"><f>${esc(f)}</f>${typeof v === 'number' ? `<v>${v}</v>` : ''}</c>`;
        else if (v === null || v === undefined || v === '') x += `<c r="${ref}" s="${s}"/>`;
        else if (typeof v === 'number') x += `<c r="${ref}" s="${s}"><v>${v}</v></c>`;
        else x += `<c r="${ref}" s="${s}" t="inlineStr"><is><t xml:space="preserve">${esc(v)}</t></is></c>`;
      });
      x += '</row>';
    });
    x += '</sheetData>';
    if (a.mesclas.length) x += `<mergeCells count="${a.mesclas.length}">${a.mesclas.map(m => `<mergeCell ref="${m}"/>`).join('')}</mergeCells>`;
    x += '<pageMargins left="0.4" right="0.4" top="0.5" bottom="0.5" header="0.3" footer="0.3"/><pageSetup orientation="landscape" paperSize="9" fitToWidth="1" fitToHeight="0"/>';
    return x + '</worksheet>';
  }
  function gerar(abas) {
    const n = abas.length;
    const arq = [
      { nome: '[Content_Types].xml', dados: `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/><Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>${abas.map((_, i) => `<Override PartName="/xl/worksheets/sheet${i + 1}.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>`).join('')}</Types>` },
      { nome: '_rels/.rels', dados: `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/></Relationships>` },
      { nome: 'xl/workbook.xml', dados: `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets>${abas.map((a, i) => `<sheet name="${esc(a.nome)}" sheetId="${i + 1}" r:id="rId${i + 1}"/>`).join('')}</sheets><calcPr calcId="191029" fullCalcOnLoad="1"/></workbook>` },
      { nome: 'xl/_rels/workbook.xml.rels', dados: `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">${abas.map((_, i) => `<Relationship Id="rId${i + 1}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet${i + 1}.xml"/>`).join('')}<Relationship Id="rId${n + 1}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/></Relationships>` },
      { nome: 'xl/styles.xml', dados: ESTILOS },
      ...abas.map((a, i) => ({ nome: `xl/worksheets/sheet${i + 1}.xml`, dados: xmlAba(a) }))
    ];
    return zip(arq);
  }

  return { ler, paraData, novaAba, gerar, S, colLetra, colNum };
})();
