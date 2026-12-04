/* graph.js — dossier-lake 出版物级微工艺 + 万级规模 HiDPI Canvas 2D 关系图谱引擎
 * 融合原作者神经网络式图谱微工艺（三层单字节点、有机微弧、水平标签避让、常驻右侧详情栏、底部实时路径链、下拉搜索）
 * 与面向大库的 Canvas 2D 架构（视口裁剪、LOD、股权穿透树/力导向/星环切换、双击动态展开、Shift+点击两点路径、5套主题联动）。
 */
(function () {
  var LETTERS = { company: '司', person: '人', product: '产', brand: '品', investor: '投', institution: '机' };

  function esc(s) {
    return String(s == null ? '' : s)
      .replace(/&/g, '&amp;').replace(/</g, '&lt;')
      .replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  }

  function hashStr(s) {
    var n = 17;
    s = String(s || '');
    for (var i = 0; i < s.length; i++) n = ((n * 31) + s.charCodeAt(i)) >>> 0;
    return n;
  }

  function readPalette() {
    var cs = getComputedStyle(document.documentElement);
    function g(k, fb) { return (cs.getPropertyValue(k) || '').trim() || fb; }
    return {
      paper: g('--paper', '#f7f8f3'),
      surface: g('--surface', '#ffffff'),
      ink: g('--ink', '#173c35'),
      text: g('--text', '#2e4c43'),
      muted: g('--muted', '#738478'),
      teal: g('--teal', '#12816d'),
      amber: g('--amber', '#a17739'),
      line: g('--line', '#dce5d9'),
      company: g('--net-company', '#173c35'),
      institution: g('--net-institution', '#12816d'),
      person: g('--net-person', '#a17739'),
      investor: g('--net-investor', '#5f7f4a'),
      brand: g('--net-brand', '#8c5b5b'),
      edge: g('--net-edge', '#83a08c')
    };
  }

  function nodeColor(p, typ) { return p[typ] || p.muted; }

  function distToQuad(px, py, x1, y1, cx, cy, x2, y2) {
    var best = 1e9, ox = x1, oy = y1;
    for (var s = 1; s <= 14; s++) {
      var t = s / 14, mt = 1 - t;
      var nx = mt * mt * x1 + 2 * mt * t * cx + t * t * x2;
      var ny = mt * mt * y1 + 2 * mt * t * cy + t * t * y2;
      var dx = nx - ox, dy = ny - oy, l2 = dx * dx + dy * dy || 1;
      var u = Math.max(0, Math.min(1, ((px - ox) * dx + (py - oy) * dy) / l2));
      var d = Math.hypot(px - (ox + u * dx), py - (oy + u * dy));
      if (d < best) best = d;
      ox = nx; oy = ny;
    }
    return best;
  }

  function getEmbeddedDossier() {
    var el = document.getElementById('dossier-data');
    if (!el) return null;
    try { return JSON.parse(el.textContent || '{}'); } catch (e) { return null; }
  }

  function initGraphPanel(panel) {
    var url = panel.getAttribute('data-graph-url');
    if (!url) return;
    var defaultLayout = panel.getAttribute('data-default-layout') || 'force';
    var scope = panel.getAttribute('data-scope') || 'company';
    var companyCode = panel.getAttribute('data-company-code') || '';

    var stage = panel.querySelector('.canvas-stage');
    var canvas = panel.querySelector('canvas');
    var inspectorEl = panel.querySelector('.network-inspector');
    var pathEl = panel.querySelector('.network-path');
    var statusEl = panel.querySelector('.net-status-text');
    var relFilterWrap = panel.querySelector('.net-rel-filters');
    var coFilterWrap = panel.querySelector('.net-co-filters');
    var searchInput = panel.querySelector('.net-search-input');
    var searchDD = panel.querySelector('.net-search-dd');
    if (!stage || !canvas) return;
    var ctx = canvas.getContext('2d');
    var dossierData = scope === 'company' ? getEmbeddedDossier() : null;

    var state = {
      nodes: [],
      edges: [],
      nodeById: {},
      rootId: '',
      layout: defaultLayout,
      relFilter: '',
      coFilter: '',
      bridgesOnly: false,
      hops: 1,
      selectedNode: null,
      selectedEdge: null,
      hoverNode: null,
      hoverEdge: null,
      pathStart: null,
      pathNodes: null,
      pathEdges: null,
      pathCustomText: '',
      tx: 0,
      ty: 0,
      scale: 1,
      w: 800,
      h: 540,
      dpr: window.devicePixelRatio || 1,
      palette: readPalette()
    };

    function resize() {
      var rect = stage.getBoundingClientRect();
      state.w = Math.max(300, rect.width || 800);
      state.h = Math.max(360, rect.height || 540);
      state.dpr = window.devicePixelRatio || 1;
      canvas.width = Math.round(state.w * state.dpr);
      canvas.height = Math.round(state.h * state.dpr);
      canvas.style.width = state.w + 'px';
      canvas.style.height = state.h + 'px';
      draw();
    }

    function computeCurveOffsets() {
      var pairCount = {}, pairSeen = {};
      state.edges.forEach(function (e) {
        var k = e.source < e.target ? (e.source + '|' + e.target) : (e.target + '|' + e.source);
        pairCount[k] = (pairCount[k] || 0) + 1;
      });
      state.edges.forEach(function (e) {
        var k = e.source < e.target ? (e.source + '|' + e.target) : (e.target + '|' + e.source);
        var tot = pairCount[k];
        var idx = pairSeen[k] || 0;
        pairSeen[k] = idx + 1;
        if (tot <= 1) {
          // 轻微有机微弧（参考原作者 bend = ±min(18, d * 0.055)）
          e._curveSign = (hashStr(k) % 2 ? 1 : -1);
          e._curveExtra = 0;
        } else {
          e._curveSign = (idx % 2 === 0 ? 1 : -1) * (e.source < e.target ? 1 : -1);
          e._curveExtra = 20 + Math.floor(idx / 2) * 18;
        }
      });
    }

    function calcNodeRadius(n) {
      if (n.is_root || n.is_hub) return 21;
      if (n.is_bridge) return 15;
      return Math.min(16, 10 + Math.sqrt(Math.max(1, n.deg || 1)) * 1.4);
    }

    // BFS 计算任意节点到 root 的最短路径（用于底部路径链与焦点高亮）
    function findPathToRoot(targetId) {
      if (!state.rootId || !targetId || targetId === state.rootId) return null;
      var q = [[state.rootId, [state.rootId], []]];
      var vis = {}; vis[state.rootId] = true;
      for (var qi = 0; qi < q.length; qi++) {
        var cur = q[qi][0], pns = q[qi][1], pes = q[qi][2];
        if (pes.length >= 5) continue;
        for (var i = 0; i < state.edges.length; i++) {
          var e = state.edges[i];
          var nxt = e.source === cur ? e.target : (e.target === cur ? e.source : null);
          if (!nxt || vis[nxt]) continue;
          var nn = pns.concat([nxt]), ne = pes.concat([e]);
          if (nxt === targetId) return { nodes: nn, edges: ne };
          vis[nxt] = true;
          q.push([nxt, nn, ne]);
        }
      }
      return null;
    }

    function applyLayout(mode) {
      state.layout = mode;
      var nodes = state.nodes, edges = state.edges, n = nodes.length;
      if (!n) return;

      if (mode === 'hierarchy' && scope === 'company') {
        var root = state.nodeById[state.rootId] || nodes[0];
        var up = [], down = [], side = [], inR = {}, outR = {};
        edges.forEach(function (e) {
          if (e.target === root.id) inR[e.source] = true;
          if (e.source === root.id) outR[e.target] = true;
        });
        nodes.forEach(function (nd) {
          if (nd.id === root.id) return;
          if (inR[nd.id]) up.push(nd);
          else if (outR[nd.id]) down.push(nd);
          else if (nd.type === 'person' || nd.type === 'brand') side.push(nd);
          else down.push(nd);
        });
        root.x = 0; root.y = 0;
        function placeRows(arr, yDir) {
          var perRow = Math.max(4, Math.ceil(Math.sqrt(arr.length * 2.1)));
          for (var i = 0; i < arr.length; i++) {
            var row = Math.floor(i / perRow), col = i % perRow;
            var inRow = Math.min(perRow, arr.length - row * perRow);
            var gapX = Math.max(135, Math.min(190, 920 / Math.max(inRow, 1)));
            arr[i].x = (col - (inRow - 1) / 2) * gapX;
            arr[i].y = yDir * (170 + row * 130) + ((col % 2) * 16 * yDir);
          }
        }
        placeRows(up, -1);
        placeRows(down, 1);
        side.forEach(function (nd, i) {
          var s = i % 2 === 0 ? -1 : 1, r = Math.floor(i / 2);
          nd.x = s * (330 + r * 105); nd.y = (r % 2 === 0 ? -36 : 36);
        });
      } else if (mode === 'radial') {
        var hubs = nodes.filter(function (nd) { return nd.is_hub || nd.is_root; });
        var bridges = nodes.filter(function (nd) { return nd.is_bridge && !nd.is_hub && !nd.is_root; });
        if (!hubs.length) hubs = [nodes[0]];
        var hubR = hubs.length > 1 ? Math.max(210, hubs.length * 36) : 0;
        hubs.forEach(function (h, i) {
          var a = (2 * Math.PI * i / hubs.length) - Math.PI / 2;
          h.x = hubR * Math.cos(a); h.y = hubR * Math.sin(a);
        });
        bridges.forEach(function (b, i) {
          var a = 2 * Math.PI * i / Math.max(bridges.length, 1);
          var r = hubR * 0.44;
          b.x = r * Math.cos(a); b.y = r * Math.sin(a);
        });
        var placed = {};
        hubs.forEach(function (h) { placed[h.id] = true; });
        bridges.forEach(function (b) { placed[b.id] = true; });
        var byHub = {};
        nodes.forEach(function (nd) {
          if (placed[nd.id]) return;
          var h = hubs.find(function (x) { return x.company_code === nd.company_code; }) || hubs[0];
          (byHub[h.id] = byHub[h.id] || []).push(nd);
        });
        Object.keys(byHub).forEach(function (hid) {
          var h = state.nodeById[hid], arr = byHub[hid];
          arr.forEach(function (nd, i) {
            var a = 2 * Math.PI * i / Math.max(arr.length, 1);
            var r = 125 + (i % 2) * 52 + Math.floor(i / 14) * 48;
            nd.x = h.x + r * Math.cos(a); nd.y = h.y + r * Math.sin(a);
          });
        });
      } else {
        // 神经网络式聚类力导向 + 水平标签防重叠推力（吸收原作者 report.js 核心布局）
        var radius = Math.max(210, Math.sqrt(n) * 52);
        var types = [];
        nodes.forEach(function (nd) { if (types.indexOf(nd.type) === -1) types.push(nd.type); });
        nodes.forEach(function (nd, i) {
          if (nd.id === state.rootId) { nd.ax = 0; nd.ay = 0; nd.x = 0; nd.y = 0; return; }
          var gi = Math.max(0, types.indexOf(nd.type));
          var baseAng = -Math.PI / 2 + (2 * Math.PI * gi / Math.max(1, types.length));
          var h = hashStr(nd.id);
          var jitter = ((h % 100) / 100 - 0.5) * (Math.PI * 1.4 / Math.max(1, types.length));
          var r = radius * (0.78 + (h % 45) / 100);
          nd.ax = Math.cos(baseAng + jitter) * r;
          nd.ay = Math.sin(baseAng + jitter) * r;
          nd.x = nd.ax; nd.y = nd.ay;
        });
        var steps = Math.min(180, Math.max(36, Math.floor(20000 / Math.max(1, n))));
        if (n > 200) steps = 42;
        for (var st = 0; st < steps; st++) {
          var alpha = 1 - st / (steps + 24);
          var fx = new Float64Array(n), fy = new Float64Array(n);
          for (var i = 0; i < n; i++) {
            fx[i] = (nodes[i].ax - nodes[i].x) * 0.018;
            fy[i] = (nodes[i].ay - nodes[i].y) * 0.018;
          }
          for (var i = 0; i < n; i++) {
            for (var j = i + 1; j < n; j++) {
              var a = nodes[i], b = nodes[j];
              var dx = a.x - b.x, dy = a.y - b.y;
              if (Math.abs(dx) + Math.abs(dy) < 0.01) { dx = 0.2; dy = 0.13; }
              var d2 = dx * dx + dy * dy, d = Math.sqrt(d2);
              var gap = calcNodeRadius(a) + calcNodeRadius(b) + 42;
              var force = Math.min(9, 1800 / (d2 + 50)) + (d < gap ? (gap - d) * 0.09 : 0);
              var px = dx / d * force, py = dy / d * force;
              fx[i] += px; fy[i] += py; fx[j] -= px; fy[j] -= py;
              // 原作者独门细节：水平标签防重叠推力
              var labelGap = n > 80 ? 88 : 128;
              if (Math.abs(dy) < 36 && Math.abs(dx) < labelGap) {
                var push = (labelGap - Math.abs(dx)) * 0.038 * (dx >= 0 ? 1 : -1);
                fx[i] += push; fx[j] -= push;
              }
            }
          }
          edges.forEach(function (e) {
            var u = state.nodeById[e.source], v = state.nodeById[e.target];
            if (!u || !v || u === v) return;
            var dx = v.x - u.x, dy = v.y - u.y, d = Math.hypot(dx, dy) || 1;
            var target = 115 + Math.min(60, ((u.deg || 1) + (v.deg || 1)) * 2.5);
            var f = (d - target) * 0.014;
            fx[u._i] += dx / d * f; fy[u._i] += dy / d * f;
            fx[v._i] -= dx / d * f; fy[v._i] -= dy / d * f;
          });
          for (var k = 0; k < n; k++) {
            if (nodes[k].id === state.rootId) continue;
            nodes[k].x += Math.max(-12, Math.min(12, fx[k])) * alpha;
            nodes[k].y += Math.max(-12, Math.min(12, fy[k])) * alpha;
          }
        }
      }
      fitView();
    }

    function fitView() {
      if (!state.nodes.length) return;
      var minX = 1e9, maxX = -1e9, minY = 1e9, maxY = -1e9;
      state.nodes.forEach(function (n) {
        if (n.x < minX) minX = n.x; if (n.x > maxX) maxX = n.x;
        if (n.y < minY) minY = n.y; if (n.y > maxY) maxY = n.y;
      });
      var pad = 95;
      var bw = Math.max(140, (maxX - minX) + pad * 2);
      var bh = Math.max(140, (maxY - minY) + pad * 2);
      state.scale = Math.max(0.22, Math.min(1.25, Math.min(state.w / bw, state.h / bh)));
      state.tx = state.w / 2 - ((minX + maxX) / 2) * state.scale;
      state.ty = state.h / 2 - ((minY + maxY) / 2) * state.scale;
      draw();
    }

    function screenToWorld(sx, sy) {
      return { x: (sx - state.tx) / state.scale, y: (sy - state.ty) / state.scale };
    }

    function getNeighborhood(centerId, maxHops) {
      var nSet = {}, eSet = {};
      nSet[centerId] = true;
      var frontier = [centerId];
      for (var h = 0; h < maxHops; h++) {
        var next = [];
        state.edges.forEach(function (e) {
          if (state.relFilter && e.type !== state.relFilter) return;
          if (nSet[e.source] && !nSet[e.target]) { nSet[e.target] = true; next.push(e.target); }
          if (nSet[e.target] && !nSet[e.source]) { nSet[e.source] = true; next.push(e.source); }
          if (frontier.indexOf(e.source) !== -1 || frontier.indexOf(e.target) !== -1) eSet[e.id] = true;
        });
        frontier = next;
      }
      return { nodes: nSet, edges: eSet };
    }

    // 渲染常驻右侧 300px 详情栏 + 底部实时路径链
    function renderInspectorAndPath() {
      if (inspectorEl) {
        if (state.selectedEdge) {
          var e = state.selectedEdge;
          var u = state.nodeById[e.source], v = state.nodeById[e.target];
          var sn = u ? u.name : e.source, tn = v ? v.name : e.target;
          var kv = [
            '<div class="kv-item"><div class="kv-label">关系方向</div><div class="kv-val">' +
            '<button type="button" class="inspect-link" data-graph-select="' + esc(e.source) + '">' + esc(sn) + '</button> → ' +
            '<button type="button" class="inspect-link" data-graph-select="' + esc(tn) + '">' + esc(tn) + '</button></div></div>'
          ];
          if (e.percent != null) kv.push('<div class="kv-item"><div class="kv-label">持股 / 权益比例</div><div class="kv-val"><strong>' + esc(e.percent) + '%</strong></div></div>');
          if (e.label) kv.push('<div class="kv-item"><div class="kv-label">口径标注</div><div class="kv-val">' + esc(e.label) + '</div></div>');
          if (e.date) kv.push('<div class="kv-item"><div class="kv-label">日期</div><div class="kv-val">' + esc(e.date) + '</div></div>');
          var srcs = (e.sources || []).map(function (sid) {
            return '<button type="button" class="source-ref" data-inspect-source="' + esc(sid) + '">' + esc(sid) + ' ↗</button>';
          }).join('');
          inspectorEl.innerHTML =
            '<div class="inspect-type">逐条关系事实 · <span class="type-tag">' + esc(e.type_label || e.type) + '</span></div>' +
            '<h3>' + esc(sn) + ' → ' + esc(tn) + '</h3>' +
            '<div class="kv-list">' + kv.join('') + '</div>' +
            (srcs ? '<div><div class="drawer-sec-title">证据来源</div><div class="source-refs">' + srcs + '</div></div>' : '');
        } else if (state.selectedNode) {
          var n = state.selectedNode;
          var rich = (dossierData && dossierData.entities && n.eid && dossierData.entities[n.eid]) || null;
          var c = nodeColor(state.palette, n.type);
          var html = '<div class="inspect-type"><i class="dot" style="background:' + c + '"></i>' +
            esc(n.type_label || n.type) + (n.is_bridge ? ' · <span style="color:var(--amber)">跨公司桥梁</span>' : '') + '</div>' +
            '<h3>' + esc(n.name) + '</h3>';
          if (rich && rich.role) html += '<div class="inspect-role">' + esc(rich.role) + '</div>';
          if (n.summary || (rich && rich.summary)) {
            html += '<p class="inspect-summary">' + esc((rich && rich.summary) || n.summary) + '</p>';
          }
          // 操作按钮
          if (rich && n.eid) {
            html += '<div style="display:flex;gap:8px;flex-wrap:wrap">' +
              '<button type="button" class="primary inspect-action" style="flex:1" data-inspect-entity="' + esc(n.eid) + '">展开完整档案 <span>↗</span></button>' +
              '<a class="secondary" href="/entity?name=' + encodeURIComponent(n.name) + '" style="padding:8px 11px;font-size:11px">反查 ↗</a></div>';
          } else {
            html += '<div style="display:flex;gap:8px;flex-wrap:wrap">' +
              '<button type="button" class="primary inspect-action" style="flex:1" data-graph-expand="' + esc(n.id) + '">展开全库 1 跳邻居 <span>＋</span></button>' +
              '<a class="secondary" href="/entity?name=' + encodeURIComponent(n.name) + '" style="padding:8px 11px;font-size:11px">反查 ↗</a></div>';
          }
          // 关键结构化字段（前 4 条）
          if (rich && rich.fields && rich.fields.length) {
            html += '<div><div class="drawer-sec-title">核心字段</div><div class="kv-list">' +
              rich.fields.slice(0, 4).map(function (f) {
                return '<div class="kv-item"><div class="kv-label">' + esc(f.label || '') + '</div><div class="kv-val">' + esc(f.value || '') + '</div></div>';
              }).join('') + '</div></div>';
          }
          // 所属公司（全景模式）
          if (scope === 'atlas' && n.companies && n.companies.length) {
            html += '<div><div class="drawer-sec-title">出现于 ' + n.companies.length + ' 份档案</div><div class="source-refs">' +
              n.companies.map(function (cc) {
                return '<a class="source-ref" href="/company/' + encodeURIComponent(cc.split('.')[0]) + '">' + esc(cc) + ' ↗</a>';
              }).join('') + '</div></div>';
          }
          // 直接关系列表（可继续点击切换节点）
          var rels = state.edges.filter(function (ed) { return ed.source === n.id || ed.target === n.id; });
          if (rels.length) {
            html += '<div><div class="drawer-sec-title">直接关系 · ' + rels.length + ' 条</div><div class="drawer-rels">' +
              rels.slice(0, 10).map(function (ed) {
                var isOut = ed.source === n.id;
                var oid = isOut ? ed.target : ed.source;
                var on = state.nodeById[oid];
                var pct = ed.percent != null ? ' <strong>' + esc(ed.percent) + '%</strong>' : '';
                return '<div class="drawer-rel-item"><div style="display:flex;gap:6px;align-items:center;flex-wrap:wrap">' +
                  '<span class="type-tag">' + esc(ed.type_label || ed.type) + '</span>' +
                  '<span>' + (isOut ? '→ ' : '← ') +
                  '<button type="button" class="inspect-link" data-graph-select="' + esc(oid) + '">' + esc(on ? on.name : oid) + '</button>' + pct + '</span></div>' +
                  (ed.label ? '<div class="muted" style="font-size:10.5px">' + esc(ed.label) + '</div>' : '') + '</div>';
              }).join('') + '</div></div>';
          }
          inspectorEl.innerHTML = html;
          inspectorEl.scrollTop = 0;
        }
      }

      // 底部实时关系路径链
      if (pathEl) {
        if (state.pathCustomText) {
          pathEl.innerHTML = '<span class="path-title">自定义穿透路径（点画布空白处清除）</span><div>' + esc(state.pathCustomText) + '</div>';
        } else if (state.selectedEdge) {
          var ed = state.selectedEdge;
          var sn = state.nodeById[ed.source], tn = state.nodeById[ed.target];
          pathEl.innerHTML = '<span class="path-title">当前选中关系</span><div class="path-chain">' +
            '<button type="button" class="path-node" data-graph-select="' + esc(ed.source) + '">' + esc(sn ? sn.name : ed.source) + '</button>' +
            '<span class="path-step"><span>' + esc(ed.label || ed.type_label) + (ed.percent != null ? ' · ' + ed.percent + '%' : '') + '</span><b>→</b></span>' +
            '<button type="button" class="path-node" data-graph-select="' + esc(ed.target) + '">' + esc(tn ? tn.name : ed.target) + '</button></div>';
        } else if (state.selectedNode) {
          var root = state.nodeById[state.rootId];
          var title = '<span class="path-title">与 ' + esc(root ? root.name : '中心主体') + ' 的关系路径</span>';
          if (state.selectedNode.id === state.rootId) {
            pathEl.innerHTML = title + '<div>调查主体 · 网络中心（点击任意周边节点查看传导路径，或 Shift+点击任意两点测算穿透）</div>';
          } else {
            var pth = findPathToRoot(state.selectedNode.id);
            if (!pth) {
              pathEl.innerHTML = title + '<div>当前子图中暂无直达中心节点的路径；可双击节点动态展开全库关联。</div>';
            } else {
              var chain = pth.nodes.map(function (pid, i) {
                var nd = state.nodeById[pid];
                var step = '';
                if (i > 0) {
                  var pe = pth.edges[i - 1];
                  var arrow = pe.source === pth.nodes[i - 1] ? '→' : '←';
                  var lbl = (pe.label || pe.type_label || '') + (pe.percent != null ? ' ' + pe.percent + '%' : '');
                  step = '<span class="path-step"><span>' + esc(lbl.slice(0, 18)) + '</span><b>' + arrow + '</b></span>';
                }
                return step + '<button type="button" class="path-node" data-graph-select="' + esc(pid) + '">' + esc(nd ? nd.name : pid) + '</button>';
              }).join('');
              pathEl.innerHTML = title + '<div class="path-chain">' + chain + '</div>';
            }
          }
        }
      }
    }

    function selectNode(node, center) {
      if (!node) return;
      state.selectedNode = node;
      state.selectedEdge = null;
      if (center) {
        state.scale = Math.max(state.scale, 1.0);
        state.tx = state.w / 2 - node.x * state.scale;
        state.ty = state.h / 2 - node.y * state.scale;
      }
      renderInspectorAndPath();
      draw();
    }

    function draw() {
      var p = state.palette;
      ctx.save();
      ctx.setTransform(state.dpr, 0, 0, state.dpr, 0, 0);
      ctx.clearRect(0, 0, state.w, state.h);

      ctx.translate(state.tx, state.ty);
      ctx.scale(state.scale, state.scale);

      var vMinX = -state.tx / state.scale - 160;
      var vMaxX = (state.w - state.tx) / state.scale + 160;
      var vMinY = -state.ty / state.scale - 160;
      var vMaxY = (state.h - state.ty) / state.scale + 160;

      // 聚焦计算：路径 > 悬停 > 选中非根节点
      var focus = null;
      var pathEdgeSet = {};
      if (state.pathNodes) {
        focus = { nodes: state.pathNodes, edges: state.pathEdges };
      } else if (state.hoverNode) {
        focus = getNeighborhood(state.hoverNode.id, state.hops);
      } else if (state.hoverEdge) {
        var ns = {}, es = {}; ns[state.hoverEdge.source] = true; ns[state.hoverEdge.target] = true; es[state.hoverEdge.id] = true;
        focus = { nodes: ns, edges: es };
      } else if (state.selectedEdge) {
        var ns2 = {}, es2 = {}; ns2[state.selectedEdge.source] = true; ns2[state.selectedEdge.target] = true; es2[state.selectedEdge.id] = true;
        focus = { nodes: ns2, edges: es2 };
      } else if (state.selectedNode && state.selectedNode.id !== state.rootId) {
        focus = getNeighborhood(state.selectedNode.id, state.hops);
        var pth = findPathToRoot(state.selectedNode.id);
        if (pth) {
          pth.nodes.forEach(function (id) { focus.nodes[id] = true; });
          pth.edges.forEach(function (e) { focus.edges[e.id] = true; pathEdgeSet[e.id] = true; });
        }
      }

      var activeNodesByRel = null;
      if (state.relFilter) {
        activeNodesByRel = {};
        state.edges.forEach(function (e) {
          if (e.type === state.relFilter) { activeNodesByRel[e.source] = true; activeNodesByRel[e.target] = true; }
        });
      }

      // 1. 有机微弧连线
      state.edges.forEach(function (e) {
        if (state.relFilter && e.type !== state.relFilter) return;
        var u = state.nodeById[e.source], v = state.nodeById[e.target];
        if (!u || !v) return;
        if (Math.max(u.x, v.x) < vMinX || Math.min(u.x, v.x) > vMaxX ||
            Math.max(u.y, v.y) < vMinY || Math.min(u.y, v.y) > vMaxY) return;

        var isHot = focus ? !!focus.edges[e.id] : false;
        var isPath = (state.pathEdges && state.pathEdges[e.id]) || pathEdgeSet[e.id];
        var alpha = focus ? (isHot ? 0.95 : 0.1) : 0.58;
        var pct = e.percent;
        var lw = pct != null ? Math.max(1.3, Math.min(3.8, 1.2 + Math.sqrt(Math.max(0, pct)) * 0.32)) : 1.35;
        if (isHot) lw += 0.9;

        var dx = v.x - u.x, dy = v.y - u.y, d = Math.hypot(dx, dy) || 1;
        var bend = (e._curveSign || 1) * (Math.min(18, d * 0.055) + (e._curveExtra || 0));
        var cpx = (u.x + v.x) / 2 - dy / d * bend;
        var cpy = (u.y + v.y) / 2 + dx / d * bend;
        e._cpx = cpx; e._cpy = cpy;

        ctx.save();
        ctx.globalAlpha = alpha;
        ctx.strokeStyle = isPath ? p.teal : (isHot ? p.teal : p.edge);
        if (state.pathEdges && state.pathEdges[e.id]) ctx.strokeStyle = p.amber;
        ctx.lineWidth = lw;
        if (e.type === 'family' || e.type === 'employment') ctx.setLineDash([4, 5]);
        else if (e.status && /exit|hist|退|曾/i.test(e.status)) ctx.setLineDash([2, 5]);
        ctx.beginPath();
        ctx.moveTo(u.x, u.y);
        ctx.quadraticCurveTo(cpx, cpy, v.x, v.y);
        ctx.stroke();

        // 箭头
        if (state.scale >= 0.48 || isHot) {
          var tr = calcNodeRadius(v) + 5;
          var adx = v.x - cpx, ady = v.y - cpy, alen = Math.hypot(adx, ady) || 1;
          var ax = v.x - adx / alen * tr, ay = v.y - ady / alen * tr;
          var ang = Math.atan2(ady, adx), asz = isHot ? 7 : 5.5;
          ctx.setLineDash([]);
          ctx.fillStyle = ctx.strokeStyle;
          ctx.beginPath();
          ctx.moveTo(ax, ay);
          ctx.lineTo(ax - asz * Math.cos(ang - 0.42), ay - asz * Math.sin(ang - 0.42));
          ctx.lineTo(ax - asz * Math.cos(ang + 0.42), ay - asz * Math.sin(ang + 0.42));
          ctx.closePath();
          ctx.fill();
        }

        // 持股比例胶囊
        if (pct != null && (state.scale >= 0.72 || isHot)) {
          var lx = 0.25 * u.x + 0.5 * cpx + 0.25 * v.x;
          var ly = 0.25 * u.y + 0.5 * cpy + 0.25 * v.y;
          var txt = (Math.round(pct * 100) / 100) + '%';
          ctx.font = '600 9.5px ui-monospace, Consolas, monospace';
          var tw = ctx.measureText(txt).width + 8;
          ctx.globalAlpha = isHot ? 0.96 : 0.85;
          ctx.fillStyle = p.surface;
          ctx.fillRect(lx - tw / 2, ly - 7, tw, 14);
          ctx.strokeStyle = isHot ? p.teal : p.line;
          ctx.lineWidth = 0.9;
          ctx.strokeRect(lx - tw / 2, ly - 7, tw, 14);
          ctx.fillStyle = isHot ? p.ink : p.muted;
          ctx.textAlign = 'center';
          ctx.textBaseline = 'middle';
          ctx.fillText(txt, lx, ly + 0.5);
        }
        ctx.restore();
      });

      // 2. 三层微雕节点（柔和外光环 + 白描边柔影圆 + 中心单字徽标）
      state.nodes.forEach(function (n) {
        if (activeNodesByRel && !activeNodesByRel[n.id]) return;
        if (n.x < vMinX || n.x > vMaxX || n.y < vMinY || n.y > vMaxY) return;
        var r = calcNodeRadius(n);
        var isSel = state.selectedNode === n || state.hoverNode === n;
        var isHot = focus ? !!focus.nodes[n.id] : false;
        var isPathStart = state.pathStart && state.pathStart.id === n.id;
        var alpha = focus ? (isHot ? 1 : 0.2) : 1;
        var c = (n.is_root || n.is_hub) ? p.ink : nodeColor(p, n.type);

        ctx.save();
        ctx.globalAlpha = alpha;

        // Layer 1: 柔和半透明外光环（halo）
        ctx.beginPath();
        ctx.arc(n.x, n.y, r + (isSel ? 7 : 5), 0, Math.PI * 2);
        ctx.strokeStyle = (n.is_bridge || isPathStart) ? p.amber : c;
        ctx.lineWidth = isSel ? 9 : 6;
        ctx.globalAlpha = alpha * (isSel ? 0.22 : (n.is_bridge ? 0.24 : 0.11));
        ctx.stroke();

        // Layer 2: 白描边柔影实体圆（core）
        ctx.globalAlpha = alpha;
        ctx.shadowColor = 'rgba(23, 60, 53, 0.16)';
        ctx.shadowBlur = 5;
        ctx.shadowOffsetY = 2;
        ctx.beginPath();
        ctx.arc(n.x, n.y, r, 0, Math.PI * 2);
        ctx.fillStyle = c;
        ctx.fill();
        ctx.shadowColor = 'transparent';
        ctx.lineWidth = 2.6;
        ctx.strokeStyle = isPathStart ? p.amber : p.surface;
        ctx.stroke();

        // Layer 3: 圆心单字徽标（主/司/人/投/机/品）
        if (r >= 9.5) {
          var ch = (n.is_root || n.is_hub) ? '主' : (LETTERS[n.type] || '档');
          ctx.fillStyle = '#ffffff';
          ctx.font = '600 ' + (r >= 18 ? '12px' : '9px') + ' "PingFang SC","Microsoft YaHei",sans-serif';
          ctx.textAlign = 'center';
          ctx.textBaseline = 'middle';
          ctx.fillText(ch, n.x, n.y + 0.5);
        }

        // 文字标签（居中置于节点正下方 + 纸色描边）
        var showLabel = isSel || isHot || n.is_root || n.is_hub || n.is_bridge ||
          (state.scale >= 0.62) || (state.scale >= 0.42 && (n.deg || 0) >= 3);
        if (showLabel) {
          var lbl = n.short || n.name;
          if (lbl.length > 11 && !isSel) lbl = lbl.slice(0, 11) + '…';
          ctx.font = (n.is_root || n.is_hub ? '750 14px ' : (isSel ? '700 12px ' : '600 11px ')) + '"PingFang SC","Microsoft YaHei",sans-serif';
          ctx.textAlign = 'center';
          ctx.textBaseline = 'top';
          var ly = n.y + r + 7;
          ctx.lineWidth = 4;
          ctx.lineJoin = 'round';
          ctx.strokeStyle = p.surface;
          ctx.strokeText(lbl, n.x, ly);
          ctx.fillStyle = isSel ? p.teal : (n.is_root || n.is_hub ? p.ink : p.text);
          ctx.fillText(lbl, n.x, ly);
        }
        ctx.restore();
      });

      ctx.restore();
    }

    function hitNode(wx, wy) {
      for (var i = state.nodes.length - 1; i >= 0; i--) {
        var n = state.nodes[i];
        var r = calcNodeRadius(n) + 6 / state.scale;
        if (Math.hypot(wx - n.x, wy - n.y) <= r) return n;
      }
      return null;
    }

    function hitEdge(wx, wy) {
      var thresh = 8 / state.scale;
      for (var i = 0; i < state.edges.length; i++) {
        var e = state.edges[i];
        if (state.relFilter && e.type !== state.relFilter) continue;
        var u = state.nodeById[e.source], v = state.nodeById[e.target];
        if (!u || !v) continue;
        var d = distToQuad(wx, wy, u.x, u.y, e._cpx != null ? e._cpx : (u.x + v.x) / 2, e._cpy != null ? e._cpy : (u.y + v.y) / 2, v.x, v.y);
        if (d <= thresh) return e;
      }
      return null;
    }

    function expandNode(hn) {
      fetch('/api/graph/expand?name=' + encodeURIComponent(hn.name))
        .then(function (r) { return r.json(); })
        .then(function (data) {
          var edgeIds = {};
          state.edges.forEach(function (e) { edgeIds[e.id] = true; });
          (data.nodes || []).forEach(function (nd, i) {
            if (!state.nodeById[nd.id]) {
              var a = 2 * Math.PI * i / Math.max(data.nodes.length, 1);
              nd.x = hn.x + 125 * Math.cos(a); nd.y = hn.y + 125 * Math.sin(a);
              nd._i = state.nodes.length;
              state.nodes.push(nd); state.nodeById[nd.id] = nd;
            }
          });
          (data.edges || []).forEach(function (ed) {
            if (!edgeIds[ed.id] && state.nodeById[ed.source] && state.nodeById[ed.target]) {
              state.edges.push(ed); edgeIds[ed.id] = true;
            }
          });
          computeCurveOffsets();
          renderInspectorAndPath();
          draw();
        });
    }

    // 右栏和路径条里的点击代理
    panel.addEventListener('click', function (e) {
      var selBtn = e.target.closest('[data-graph-select]');
      if (selBtn) {
        var nd = state.nodeById[selBtn.getAttribute('data-graph-select')];
        if (nd) selectNode(nd, true);
        return;
      }
      var expBtn = e.target.closest('[data-graph-expand]');
      if (expBtn) {
        var nd2 = state.nodeById[expBtn.getAttribute('data-graph-expand')];
        if (nd2) expandNode(nd2);
      }
    });

    // 画布指针事件
    var dragNode = null, panning = false, sx0 = 0, sy0 = 0, tx0 = 0, ty0 = 0, moved = 0;

    canvas.addEventListener('pointerdown', function (e) {
      if (e.button !== 0) return;
      var rect = canvas.getBoundingClientRect();
      var w = screenToWorld(e.clientX - rect.left, e.clientY - rect.top);
      sx0 = e.clientX; sy0 = e.clientY; moved = 0;
      var hn = hitNode(w.x, w.y);
      if (hn) { dragNode = hn; canvas.setPointerCapture(e.pointerId); }
      else { panning = true; tx0 = state.tx; ty0 = state.ty; stage.classList.add('is-panning'); canvas.setPointerCapture(e.pointerId); }
    });

    canvas.addEventListener('pointermove', function (e) {
      var rect = canvas.getBoundingClientRect();
      var w = screenToWorld(e.clientX - rect.left, e.clientY - rect.top);
      if (dragNode) {
        moved += Math.abs(e.clientX - sx0) + Math.abs(e.clientY - sy0);
        dragNode.x = w.x; dragNode.y = w.y; draw(); return;
      }
      if (panning) {
        moved += Math.abs(e.clientX - sx0) + Math.abs(e.clientY - sy0);
        state.tx = tx0 + (e.clientX - sx0); state.ty = ty0 + (e.clientY - sy0); draw(); return;
      }
      var hn = hitNode(w.x, w.y);
      var he = hn ? null : hitEdge(w.x, w.y);
      if (hn !== state.hoverNode || he !== state.hoverEdge) {
        state.hoverNode = hn; state.hoverEdge = he;
        canvas.style.cursor = (hn || he) ? 'pointer' : 'grab';
        draw();
      }
    });

    canvas.addEventListener('pointerup', function (e) {
      var wasMoved = moved > 5;
      dragNode = null; panning = false; stage.classList.remove('is-panning');
      if (wasMoved) return;
      var rect = canvas.getBoundingClientRect();
      var w = screenToWorld(e.clientX - rect.left, e.clientY - rect.top);
      var hn = hitNode(w.x, w.y);
      if (hn) {
        if (e.shiftKey) {
          if (!state.pathStart) {
            state.pathStart = hn; state.pathNodes = null; state.pathEdges = null;
            state.pathCustomText = '起点：' + hn.name + '（请 Shift+点击 另一节点测算传导路径）';
            renderInspectorAndPath(); draw();
          } else {
            var a = state.pathStart, b = hn; state.pathStart = null;
            var purl = '/api/graph/path?from=' + encodeURIComponent(a.id) + '&to=' + encodeURIComponent(b.id) +
              (companyCode ? '&company=' + encodeURIComponent(companyCode) : '');
            fetch(purl).then(function (r) { return r.json(); }).then(function (res) {
              if (res.found) {
                var pn = {}, pe = {};
                res.node_ids.forEach(function (id) { pn[id] = true; });
                res.edge_ids.forEach(function (id) { pe[id] = true; });
                state.pathNodes = pn; state.pathEdges = pe;
                state.pathCustomText = a.name + ' ⇄ ' + b.name + '：' + res.hops + ' 跳' +
                  (res.effective_percent != null ? ' · 累计穿透约 ' + res.effective_percent + '%' : '');
              } else {
                state.pathNodes = null; state.pathEdges = null;
                state.pathCustomText = '未找到 ' + a.name + ' 与 ' + b.name + ' 间的 6 跳内路径';
              }
              renderInspectorAndPath(); draw();
            });
          }
          return;
        }
        state.pathStart = null; state.pathNodes = null; state.pathEdges = null; state.pathCustomText = '';
        selectNode(hn, false);
        return;
      }
      var he = hitEdge(w.x, w.y);
      if (he) {
        state.selectedEdge = he;
        renderInspectorAndPath();
        draw();
        return;
      }
      if (state.pathNodes || state.pathStart || state.selectedEdge) {
        state.pathStart = null; state.pathNodes = null; state.pathEdges = null; state.pathCustomText = '';
        state.selectedEdge = null;
        renderInspectorAndPath(); draw();
      }
    });

    canvas.addEventListener('dblclick', function (e) {
      var rect = canvas.getBoundingClientRect();
      var w = screenToWorld(e.clientX - rect.left, e.clientY - rect.top);
      var hn = hitNode(w.x, w.y);
      if (!hn) return;
      if (scope === 'atlas') expandNode(hn);
      else window.location.href = '/entity?name=' + encodeURIComponent(hn.name);
    });

    canvas.addEventListener('wheel', function (e) {
      if (!e.ctrlKey && !e.metaKey && !panel.classList.contains('is-fullscreen')) return;
      e.preventDefault();
      var rect = canvas.getBoundingClientRect();
      var sx = e.clientX - rect.left, sy = e.clientY - rect.top;
      var factor = e.deltaY < 0 ? 1.14 : 0.87;
      var ns = Math.max(0.2, Math.min(4.0, state.scale * factor));
      state.tx = sx - (sx - state.tx) * (ns / state.scale);
      state.ty = sy - (sy - state.ty) * (ns / state.scale);
      state.scale = ns; draw();
    }, { passive: false });

    // 下拉联想搜索（原作者精髓交互）
    if (searchInput && searchDD) {
      searchInput.addEventListener('input', function () {
        var kw = searchInput.value.trim().toLowerCase();
        if (!kw) { searchDD.hidden = true; return; }
        var hits = state.nodes.filter(function (n) {
          return n.name.toLowerCase().indexOf(kw) !== -1 || (n.company_code || '').toLowerCase().indexOf(kw) !== -1;
        }).slice(0, 10);
        if (!hits.length) {
          searchDD.innerHTML = '<div class="muted" style="padding:10px;font-size:11.5px">未匹配到主体</div>';
        } else {
          searchDD.innerHTML = hits.map(function (n) {
            return '<button type="button" class="net-search-item" data-pick-node="' + esc(n.id) + '">' +
              '<i class="dot" style="background:' + nodeColor(state.palette, n.type) + ';margin-top:5px"></i>' +
              '<span><strong>' + esc(n.name) + '</strong><small>' + esc(n.type_label || n.type) +
              (n.company_code ? ' · ' + esc(n.company_code) : '') + '</small></span></button>';
          }).join('');
        }
        searchDD.hidden = false;
      });
      searchDD.addEventListener('click', function (e) {
        var b = e.target.closest('[data-pick-node]');
        if (!b) return;
        var nd = state.nodeById[b.getAttribute('data-pick-node')];
        if (nd) { selectNode(nd, true); searchDD.hidden = true; searchInput.value = nd.name; }
      });
      document.addEventListener('click', function (e) {
        if (!e.target.closest('.net-search-box')) searchDD.hidden = true;
      });
    }

    // 视图切换 / 缩放 / 全屏 / PNG / 桥梁筛选
    panel.querySelectorAll('[data-layout]').forEach(function (btn) {
      btn.addEventListener('click', function () {
        panel.querySelectorAll('[data-layout]').forEach(function (b) { b.classList.remove('active'); });
        btn.classList.add('active');
        applyLayout(btn.getAttribute('data-layout'));
      });
    });
    var bIn = panel.querySelector('[data-net-zoom="in"]');
    var bOut = panel.querySelector('[data-net-zoom="out"]');
    var bFit = panel.querySelector('[data-net-zoom="reset"]');
    var bCenter = panel.querySelector('[data-net-zoom="root"]');
    var bFull = panel.querySelector('[data-net-action="fullscreen"]');
    var bPng = panel.querySelector('[data-net-action="export"]');
    var bBridge = panel.querySelector('[data-net-action="bridges"]');

    if (bIn) bIn.addEventListener('click', function () {
      var ns = Math.min(4.0, state.scale * 1.25);
      state.tx = state.w / 2 - (state.w / 2 - state.tx) * (ns / state.scale);
      state.ty = state.h / 2 - (state.h / 2 - state.ty) * (ns / state.scale);
      state.scale = ns; draw();
    });
    if (bOut) bOut.addEventListener('click', function () {
      var ns = Math.max(0.2, state.scale / 1.25);
      state.tx = state.w / 2 - (state.w / 2 - state.tx) * (ns / state.scale);
      state.ty = state.h / 2 - (state.h / 2 - state.ty) * (ns / state.scale);
      state.scale = ns; draw();
    });
    if (bFit) bFit.addEventListener('click', fitView);
    if (bCenter) bCenter.addEventListener('click', function () {
      var r = state.nodeById[state.rootId];
      if (r) selectNode(r, true);
    });
    if (bFull) bFull.addEventListener('click', function () {
      panel.classList.toggle('is-fullscreen');
      bFull.textContent = panel.classList.contains('is-fullscreen') ? '退出全屏 ×' : '全屏 ↗';
      setTimeout(resize, 30);
    });
    if (bPng) bPng.addEventListener('click', function () {
      var a = document.createElement('a');
      a.download = (companyCode || 'dossier-atlas') + '-graph.png';
      a.href = canvas.toDataURL('image/png');
      a.click();
    });
    if (bBridge) bBridge.addEventListener('click', function () {
      state.bridgesOnly = !state.bridgesOnly;
      bBridge.classList.toggle('active', state.bridgesOnly);
      loadGraph();
    });

    function buildFilterButtons(data) {
      if (relFilterWrap && data.rel_types) {
        var html = '<button type="button" class="active" data-rt="">全部关系</button>';
        data.rel_types.forEach(function (rt) {
          html += '<button type="button" data-rt="' + esc(rt.id) + '">' + esc(rt.label) + ' (' + rt.count + ')</button>';
        });
        relFilterWrap.innerHTML = html;
        relFilterWrap.querySelectorAll('button').forEach(function (b) {
          b.addEventListener('click', function () {
            relFilterWrap.querySelectorAll('button').forEach(function (x) { x.classList.remove('active'); });
            b.classList.add('active');
            state.relFilter = b.getAttribute('data-rt');
            draw();
          });
        });
      }
      if (coFilterWrap && data.companies && !coFilterWrap.dataset.built) {
        coFilterWrap.dataset.built = '1';
        var chtml = '<button type="button" class="active" data-co="">全部档案</button>';
        data.companies.slice(0, 16).forEach(function (c) {
          chtml += '<button type="button" data-co="' + esc(c.code.split('.')[0]) + '">' + esc(c.title) + '</button>';
        });
        coFilterWrap.innerHTML = chtml;
        coFilterWrap.querySelectorAll('button').forEach(function (b) {
          b.addEventListener('click', function () {
            coFilterWrap.querySelectorAll('button').forEach(function (x) { x.classList.remove('active'); });
            b.classList.add('active');
            state.coFilter = b.getAttribute('data-co');
            loadGraph();
          });
        });
      }
    }

    function loadGraph() {
      var reqUrl = url;
      if (scope === 'atlas') {
        var sep = url.indexOf('?') === -1 ? '?' : '&';
        var qs = [];
        if (state.coFilter) qs.push('company=' + encodeURIComponent(state.coFilter));
        if (state.bridgesOnly) qs.push('bridges_only=1');
        if (qs.length) reqUrl = url + sep + qs.join('&');
      }
      fetch(reqUrl).then(function (r) { return r.json(); }).then(function (data) {
        state.nodes = (data.nodes || []).map(function (n, i) { n._i = i; n.x = 0; n.y = 0; return n; });
        state.edges = data.edges || [];
        state.nodeById = {};
        state.nodes.forEach(function (n) { state.nodeById[n.id] = n; });
        state.rootId = data.root_id || (state.nodes[0] ? state.nodes[0].id : '');
        state.relFilter = '';
        state.selectedNode = state.nodeById[state.rootId] || state.nodes[0] || null;
        state.selectedEdge = null;
        computeCurveOffsets();
        buildFilterButtons(data);
        if (statusEl && data.stats) {
          var st = data.stats;
          statusEl.textContent = st.loaded_nodes + ' / ' + st.total_entities + ' 主体 · ' +
            st.loaded_edges + ' 条关系 · ' + st.bridges + ' 个跨档桥梁';
        }
        applyLayout(state.layout);
        renderInspectorAndPath();
      }).catch(function () {
        if (statusEl) statusEl.textContent = '图谱数据加载失败';
      });
    }

    window.addEventListener('dossier-theme-change', function () {
      state.palette = readPalette();
      draw();
    });
    if ('ResizeObserver' in window) new ResizeObserver(resize).observe(stage);
    else window.addEventListener('resize', resize);
    resize();
    loadGraph();
  }

  document.addEventListener('DOMContentLoaded', function () {
    document.querySelectorAll('.graph-canvas-panel').forEach(initGraphPanel);
  });
})();
