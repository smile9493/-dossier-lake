/* graph.js — dossier-lake 高性能 HiDPI Canvas 2D 关系图谱引擎
 * 特性：
 *   - 视口裁剪 + LOD 细节分层（缩小时隐藏次要文字与箭头，放大渐显持股%胶囊）
 *   - 3 种布局一键切换：上下游股权穿透树（hierarchy）/ 力导向（force）/ 星环星座（radial）
 *   - 节点形状区分类型（公司双环/人物圆/机构菱形/投资方六边形/品牌胶囊），线宽映射持股%，平行多边自动贝塞尔弯曲
 *   - 5 套 CSS 主题实时联动换肤
 *   - 节点拖拽 / 画布平移缩放 / 图内搜索定位 / 1跳&2跳聚焦 / 单击边查证据 / 双击动态展开全库邻居 / Shift+点击路径追踪 / 全屏 / 导出高清PNG
 */
(function () {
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

  function nodeColor(p, typ) {
    return p[typ] || p.muted;
  }

  function distToQuad(px, py, x1, y1, cx, cy, x2, y2) {
    var best = 1e9;
    var steps = 14;
    var ox = x1, oy = y1;
    for (var s = 1; s <= steps; s++) {
      var t = s / steps, mt = 1 - t;
      var nx = mt * mt * x1 + 2 * mt * t * cx + t * t * x2;
      var ny = mt * mt * y1 + 2 * mt * t * cy + t * t * y2;
      var dx = nx - ox, dy = ny - oy;
      var l2 = dx * dx + dy * dy || 1;
      var u = Math.max(0, Math.min(1, ((px - ox) * dx + (py - oy) * dy) / l2));
      var d = Math.hypot(px - (ox + u * dx), py - (oy + u * dy));
      if (d < best) best = d;
      ox = nx; oy = ny;
    }
    return best;
  }

  function initGraphPanel(panel) {
    var url = panel.getAttribute('data-graph-url');
    if (!url) return;
    var defaultLayout = panel.getAttribute('data-default-layout') || 'hierarchy';
    var scope = panel.getAttribute('data-scope') || 'company';
    var companyCode = panel.getAttribute('data-company-code') || '';

    var stage = panel.querySelector('.canvas-stage');
    var canvas = panel.querySelector('canvas');
    var infoEl = panel.querySelector('.net-hover-info');
    var statusEl = panel.querySelector('.net-status-text');
    var relFilterWrap = panel.querySelector('.net-rel-filters');
    var coFilterWrap = panel.querySelector('.net-co-filters');
    var searchInput = panel.querySelector('.net-search-input');
    if (!stage || !canvas) return;
    var ctx = canvas.getContext('2d');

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
      searchKw: '',
      hoverNode: null,
      hoverEdge: null,
      pathStart: null,
      pathNodes: null,
      pathEdges: null,
      pathInfo: '',
      tx: 0,
      ty: 0,
      scale: 1,
      w: 960,
      h: 580,
      dpr: window.devicePixelRatio || 1,
      palette: readPalette()
    };

    function resize() {
      var rect = stage.getBoundingClientRect();
      state.w = Math.max(320, rect.width || 960);
      state.h = Math.max(380, rect.height || 580);
      state.dpr = window.devicePixelRatio || 1;
      canvas.width = Math.round(state.w * state.dpr);
      canvas.height = Math.round(state.h * state.dpr);
      canvas.style.width = state.w + 'px';
      canvas.style.height = state.h + 'px';
      draw();
    }

    function computeCurveOffsets() {
      var pairCount = {};
      state.edges.forEach(function (e) {
        var k = e.source < e.target ? (e.source + '|' + e.target) : (e.target + '|' + e.source);
        pairCount[k] = (pairCount[k] || 0) + 1;
      });
      var pairSeen = {};
      state.edges.forEach(function (e) {
        var k = e.source < e.target ? (e.source + '|' + e.target) : (e.target + '|' + e.source);
        var tot = pairCount[k];
        if (tot <= 1) { e._curve = 0; return; }
        var idx = pairSeen[k] || 0;
        pairSeen[k] = idx + 1;
        var sign = (idx % 2 === 0 ? 1 : -1) * (e.source < e.target ? 1 : -1);
        e._curve = sign * (26 + Math.floor(idx / 2) * 20);
      });
    }

    function calcNodeRadius(n) {
      if (n.is_root || n.is_hub) return 15;
      if (n.is_bridge) return 12;
      return 6.5 + Math.min(n.deg || 1, 8) * 0.9;
    }

    function applyLayout(mode) {
      state.layout = mode;
      var nodes = state.nodes;
      var edges = state.edges;
      var n = nodes.length;
      if (!n) return;

      if (mode === 'hierarchy' && scope === 'company') {
        var root = state.nodeById[state.rootId] || nodes[0];
        var up = [], down = [], side = [];
        var inToRoot = {}, outFromRoot = {};
        edges.forEach(function (e) {
          if (e.target === root.id) inToRoot[e.source] = true;
          if (e.source === root.id) outFromRoot[e.target] = true;
        });
        nodes.forEach(function (nd) {
          if (nd.id === root.id) return;
          if (inToRoot[nd.id]) up.push(nd);
          else if (outFromRoot[nd.id]) down.push(nd);
          else if (nd.type === 'person' || nd.type === 'brand') side.push(nd);
          else down.push(nd);
        });
        root.x = 0; root.y = 0;
        function placeRows(arr, yDir) {
          var perRow = Math.max(5, Math.ceil(Math.sqrt(arr.length * 2.2)));
          for (var i = 0; i < arr.length; i++) {
            var row = Math.floor(i / perRow);
            var col = i % perRow;
            var inThisRow = Math.min(perRow, arr.length - row * perRow);
            var gapX = Math.max(125, Math.min(185, 920 / Math.max(inThisRow, 1)));
            arr[i].x = (col - (inThisRow - 1) / 2) * gapX;
            arr[i].y = yDir * (165 + row * 125) + ((col % 2) * 14 * yDir);
          }
        }
        placeRows(up, -1);
        placeRows(down, 1);
        side.forEach(function (nd, i) {
          var s = i % 2 === 0 ? -1 : 1;
          var r = Math.floor(i / 2);
          nd.x = s * (340 + r * 95);
          nd.y = (r % 2 === 0 ? -40 : 40);
        });
      } else if (mode === 'radial') {
        var hubs = nodes.filter(function (nd) { return nd.is_hub || nd.is_root; });
        var bridges = nodes.filter(function (nd) { return nd.is_bridge && !nd.is_hub && !nd.is_root; });
        if (!hubs.length) hubs = [nodes[0]];
        var hubR = hubs.length > 1 ? Math.max(200, hubs.length * 42) : 0;
        hubs.forEach(function (h, i) {
          var a = (2 * Math.PI * i / hubs.length) - Math.PI / 2;
          h.x = hubR * Math.cos(a);
          h.y = hubR * Math.sin(a);
        });
        bridges.forEach(function (b, i) {
          var a = 2 * Math.PI * i / Math.max(bridges.length, 1);
          var r = hubR * 0.42;
          b.x = r * Math.cos(a);
          b.y = r * Math.sin(a);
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
          var h = state.nodeById[hid];
          var arr = byHub[hid];
          arr.forEach(function (nd, i) {
            var a = 2 * Math.PI * i / Math.max(arr.length, 1);
            var r = 115 + (i % 2) * 52 + Math.floor(i / 14) * 45;
            nd.x = h.x + r * Math.cos(a);
            nd.y = h.y + r * Math.sin(a);
          });
        });
      } else {
        // 确定性快速力导向（限制复杂度以支持大库）
        var R = Math.max(220, Math.sqrt(n) * 65);
        nodes.forEach(function (nd, i) {
          if (nd.id === state.rootId) { nd.x = 0; nd.y = 0; return; }
          var a = 2.39996 * i;
          var r = R * Math.sqrt((i + 1) / n);
          nd.x = r * Math.cos(a);
          nd.y = r * Math.sin(a);
        });
        var kopt = Math.sqrt((R * 2) * (R * 2) / Math.max(n, 1)) * 0.72;
        var iters = Math.min(180, Math.max(40, Math.floor(26000 / Math.max(n * n, 1) * 8)));
        if (n > 220) iters = 45;
        for (var it = 0; it < iters; it++) {
          var dxArr = new Float64Array(n), dyArr = new Float64Array(n);
          for (var i = 0; i < n; i++) {
            for (var j = i + 1; j < n; j++) {
              var dx = nodes[i].x - nodes[j].x;
              var dy = nodes[i].y - nodes[j].y;
              var d = Math.hypot(dx, dy) || 0.5;
              var f = (kopt * kopt) / d;
              dxArr[i] += dx / d * f; dyArr[i] += dy / d * f;
              dxArr[j] -= dx / d * f; dyArr[j] -= dy / d * f;
            }
          }
          edges.forEach(function (e) {
            var u = state.nodeById[e.source], v = state.nodeById[e.target];
            if (!u || !v) return;
            var dx = u.x - v.x, dy = u.y - v.y;
            var d = Math.hypot(dx, dy) || 0.01;
            var f = (d * d) / kopt;
            dxArr[u._i] -= dx / d * f; dyArr[u._i] -= dy / d * f;
            dxArr[v._i] += dx / d * f; dyArr[v._i] += dy / d * f;
          });
          var temp = 44 * (1 - it / iters) + 2;
          for (var k = 0; k < n; k++) {
            if (nodes[k].id === state.rootId) continue;
            var dl = Math.hypot(dxArr[k], dyArr[k]) || 0.01;
            nodes[k].x += dxArr[k] / dl * Math.min(dl, temp);
            nodes[k].y += dyArr[k] / dl * Math.min(dl, temp);
          }
        }
      }
      fitView();
    }

    function fitView() {
      if (!state.nodes.length) return;
      var minX = 1e9, maxX = -1e9, minY = 1e9, maxY = -1e9;
      state.nodes.forEach(function (n) {
        if (n.x < minX) minX = n.x;
        if (n.x > maxX) maxX = n.x;
        if (n.y < minY) minY = n.y;
        if (n.y > maxY) maxY = n.y;
      });
      var pad = 95;
      var bw = Math.max(120, (maxX - minX) + pad * 2);
      var bh = Math.max(120, (maxY - minY) + pad * 2);
      state.scale = Math.max(0.2, Math.min(1.35, Math.min(state.w / bw, state.h / bh)));
      var cx = (minX + maxX) / 2, cy = (minY + maxY) / 2;
      state.tx = state.w / 2 - cx * state.scale;
      state.ty = state.h / 2 - cy * state.scale;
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

    function drawShape(c, n, r, fill, stroke, lw) {
      c.beginPath();
      if (n.type === 'institution') {
        // 圆角菱形
        c.moveTo(n.x, n.y - r * 1.15);
        c.lineTo(n.x + r * 1.15, n.y);
        c.lineTo(n.x, n.y + r * 1.15);
        c.lineTo(n.x - r * 1.15, n.y);
        c.closePath();
      } else if (n.type === 'investor') {
        // 六边形
        for (var i = 0; i < 6; i++) {
          var a = Math.PI / 3 * i - Math.PI / 6;
          var px = n.x + r * 1.1 * Math.cos(a);
          var py = n.y + r * 1.1 * Math.sin(a);
          if (i === 0) c.moveTo(px, py); else c.lineTo(px, py);
        }
        c.closePath();
      } else if (n.type === 'brand') {
        // 胶囊矩形
        var rw = r * 1.6, rh = r * 0.95;
        c.roundRect ? c.roundRect(n.x - rw, n.y - rh, rw * 2, rh * 2, rh) : c.rect(n.x - rw, n.y - rh, rw * 2, rh * 2);
      } else {
        c.arc(n.x, n.y, r, 0, Math.PI * 2);
      }
      c.fillStyle = fill;
      c.fill();
      if (stroke) {
        c.strokeStyle = stroke;
        c.lineWidth = lw || 2;
        c.stroke();
      }
      if (n.is_root || n.is_hub || n.is_bridge) {
        c.beginPath();
        c.arc(n.x, n.y, r + 4.5, 0, Math.PI * 2);
        c.strokeStyle = n.is_bridge ? state.palette.amber : fill;
        c.lineWidth = n.is_bridge ? 2.2 : 1.3;
        c.globalAlpha *= 0.65;
        c.stroke();
      }
    }

    function draw() {
      var p = state.palette;
      ctx.save();
      ctx.setTransform(state.dpr, 0, 0, state.dpr, 0, 0);
      ctx.fillStyle = p.surface;
      ctx.fillRect(0, 0, state.w, state.h);

      // 细微点阵背景（随主题适配）
      if (state.scale > 0.45) {
        ctx.fillStyle = p.line;
        ctx.globalAlpha = 0.45;
        var step = 36 * state.scale;
        var ox = ((state.tx % step) + step) % step;
        var oy = ((state.ty % step) + step) % step;
        for (var gx = ox; gx < state.w; gx += step) {
          for (var gy = oy; gy < state.h; gy += step) {
            ctx.fillRect(gx, gy, 1.3, 1.3);
          }
        }
        ctx.globalAlpha = 1;
      }

      ctx.translate(state.tx, state.ty);
      ctx.scale(state.scale, state.scale);

      // 视口世界坐标边界（裁剪）
      var vMinX = -state.tx / state.scale - 140;
      var vMaxX = (state.w - state.tx) / state.scale + 140;
      var vMinY = -state.ty / state.scale - 140;
      var vMaxY = (state.h - state.ty) / state.scale + 140;

      // 聚焦集合计算
      var focus = null;
      if (state.pathNodes) {
        focus = { nodes: state.pathNodes, edges: state.pathEdges };
      } else if (state.hoverNode) {
        focus = getNeighborhood(state.hoverNode.id, state.hops);
      } else if (state.hoverEdge) {
        var ns = {}, es = {};
        ns[state.hoverEdge.source] = true;
        ns[state.hoverEdge.target] = true;
        es[state.hoverEdge.id] = true;
        focus = { nodes: ns, edges: es };
      }

      var activeNodesByRel = null;
      if (state.relFilter) {
        activeNodesByRel = {};
        state.edges.forEach(function (e) {
          if (e.type === state.relFilter) {
            activeNodesByRel[e.source] = true;
            activeNodesByRel[e.target] = true;
          }
        });
      }

      // 1. 绘制连线
      state.edges.forEach(function (e) {
        if (state.relFilter && e.type !== state.relFilter) return;
        var u = state.nodeById[e.source], v = state.nodeById[e.target];
        if (!u || !v) return;
        if (Math.max(u.x, v.x) < vMinX || Math.min(u.x, v.x) > vMaxX ||
            Math.max(u.y, v.y) < vMinY || Math.min(u.y, v.y) > vMaxY) return;

        var isHot = focus ? !!focus.edges[e.id] : false;
        var isPath = state.pathEdges && state.pathEdges[e.id];
        var alpha = focus ? (isHot ? 0.96 : 0.08) : 0.56;
        var pct = e.percent;
        var lw = pct != null ? Math.max(1.3, Math.min(4.2, 1.2 + Math.sqrt(Math.max(0, pct)) * 0.36)) : 1.35;
        if (isHot) lw += 0.9;

        var mx = (u.x + v.x) / 2, my = (u.y + v.y) / 2;
        var dx = v.x - u.x, dy = v.y - u.y, len = Math.hypot(dx, dy) || 1;
        var nx = -dy / len, ny = dx / len;
        var cpx = mx + nx * (e._curve || 0);
        var cpy = my + ny * (e._curve || 0);
        e._cpx = cpx; e._cpy = cpy;

        ctx.save();
        ctx.globalAlpha = alpha;
        ctx.strokeStyle = isPath ? p.amber : (isHot ? p.teal : p.edge);
        ctx.lineWidth = lw;
        if (e.type === 'family' || e.type === 'employment') ctx.setLineDash([5, 4]);
        else if (e.status && /exit|hist|退|曾/i.test(e.status)) ctx.setLineDash([2, 4]);
        ctx.beginPath();
        ctx.moveTo(u.x, u.y);
        ctx.quadraticCurveTo(cpx, cpy, v.x, v.y);
        ctx.stroke();

        // 箭头（LOD >= 0.48 或聚焦时）
        if (state.scale >= 0.48 || isHot) {
          var tr = calcNodeRadius(v) + 5;
          var adx = v.x - cpx, ady = v.y - cpy, alen = Math.hypot(adx, ady) || 1;
          var ax = v.x - adx / alen * tr;
          var ay = v.y - ady / alen * tr;
          var ang = Math.atan2(ady, adx);
          var asz = isHot ? 7.5 : 6;
          ctx.setLineDash([]);
          ctx.fillStyle = ctx.strokeStyle;
          ctx.beginPath();
          ctx.moveTo(ax, ay);
          ctx.lineTo(ax - asz * Math.cos(ang - 0.42), ay - asz * Math.sin(ang - 0.42));
          ctx.lineTo(ax - asz * Math.cos(ang + 0.42), ay - asz * Math.sin(ang + 0.42));
          ctx.closePath();
          ctx.fill();
        }

        // 持股比例胶囊（LOD >= 0.68 或聚焦时）
        if (pct != null && (state.scale >= 0.68 || isHot)) {
          var lx = 0.25 * u.x + 0.5 * cpx + 0.25 * v.x;
          var ly = 0.25 * u.y + 0.5 * cpy + 0.25 * v.y;
          var txt = (Math.round(pct * 100) / 100) + '%';
          ctx.font = '600 9.5px ui-monospace, Consolas, monospace';
          var tw = ctx.measureText(txt).width + 8;
          ctx.globalAlpha = isHot ? 0.96 : 0.82;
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

      // 2. 绘制节点
      var kw = state.searchKw.toLowerCase();
      state.nodes.forEach(function (n) {
        if (activeNodesByRel && !activeNodesByRel[n.id]) return;
        if (n.x < vMinX || n.x > vMaxX || n.y < vMinY || n.y > vMaxY) return;
        var r = calcNodeRadius(n);
        var isHot = focus ? !!focus.nodes[n.id] : false;
        var isMatch = kw && (n.name.toLowerCase().indexOf(kw) !== -1 || (n.company_code || '').toLowerCase().indexOf(kw) !== -1);
        var isPathStart = state.pathStart && state.pathStart.id === n.id;
        var alpha = focus ? (isHot ? 1 : 0.14) : (kw ? (isMatch ? 1 : 0.2) : 1);

        ctx.save();
        ctx.globalAlpha = alpha;
        var fill = nodeColor(p, n.type);
        var stroke = (isPathStart || isMatch || state.hoverNode === n) ? p.amber : (n.is_root || n.is_hub ? p.paper : null);
        drawShape(ctx, n, r, fill, stroke, (isPathStart || isMatch) ? 3 : 2.2);

        // 文字标签（LOD 分层 + 象限避让）
        var showLabel = isHot || isMatch || n.is_root || n.is_hub || n.is_bridge ||
          (state.scale >= 0.72) || (state.scale >= 0.45 && (n.deg || 0) >= 3);
        if (showLabel) {
          var lbl = n.short || n.name;
          if (lbl.length > 11 && !isHot) lbl = lbl.slice(0, 11) + '…';
          ctx.globalAlpha = alpha;
          ctx.font = (n.is_root || n.is_hub || isHot ? '650 11.5px ' : '500 10.5px ') + '"PingFang SC","Microsoft YaHei",sans-serif';
          ctx.textBaseline = 'middle';
          var lx, ly;
          if (n.is_root || n.is_hub) {
            ctx.textAlign = 'center';
            lx = n.x; ly = n.y + r + 15;
          } else if (n.x < -40 && state.layout !== 'hierarchy') {
            ctx.textAlign = 'right';
            lx = n.x - r - 6; ly = n.y;
          } else if (state.layout === 'hierarchy' && n.y < 0) {
            ctx.textAlign = 'center';
            lx = n.x; ly = n.y - r - 11;
          } else if (state.layout === 'hierarchy' && n.y > 0) {
            ctx.textAlign = 'center';
            lx = n.x; ly = n.y + r + 12;
          } else {
            ctx.textAlign = 'left';
            lx = n.x + r + 6; ly = n.y;
          }
          // 纸色文字描边防穿线
          ctx.lineWidth = 3.2;
          ctx.strokeStyle = p.surface;
          ctx.strokeText(lbl, lx, ly);
          ctx.fillStyle = isHot || isMatch ? p.teal : p.ink;
          ctx.fillText(lbl, lx, ly);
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

    function updateHint(text) {
      if (infoEl) infoEl.textContent = text || state.pathInfo || '';
    }

    // 交互事件：拖拽节点 / 平移画布 / 滚轮缩放 / 点击节点或连线 / 双击展开 / Shift+点击路径
    var dragNode = null, panning = false, sx0 = 0, sy0 = 0, tx0 = 0, ty0 = 0, moved = 0;

    canvas.addEventListener('pointerdown', function (e) {
      if (e.button !== 0) return;
      var rect = canvas.getBoundingClientRect();
      var sx = e.clientX - rect.left, sy = e.clientY - rect.top;
      var w = screenToWorld(sx, sy);
      sx0 = e.clientX; sy0 = e.clientY; moved = 0;
      var hn = hitNode(w.x, w.y);
      if (hn) {
        dragNode = hn;
        canvas.setPointerCapture(e.pointerId);
      } else {
        panning = true;
        tx0 = state.tx; ty0 = state.ty;
        stage.classList.add('is-panning');
        canvas.setPointerCapture(e.pointerId);
      }
    });

    canvas.addEventListener('pointermove', function (e) {
      var rect = canvas.getBoundingClientRect();
      var sx = e.clientX - rect.left, sy = e.clientY - rect.top;
      var w = screenToWorld(sx, sy);
      if (dragNode) {
        moved += Math.abs(e.clientX - sx0) + Math.abs(e.clientY - sy0);
        dragNode.x = w.x; dragNode.y = w.y;
        draw();
        return;
      }
      if (panning) {
        moved += Math.abs(e.clientX - sx0) + Math.abs(e.clientY - sy0);
        state.tx = tx0 + (e.clientX - sx0);
        state.ty = ty0 + (e.clientY - sy0);
        draw();
        return;
      }
      var hn = hitNode(w.x, w.y);
      var he = hn ? null : hitEdge(w.x, w.y);
      if (hn !== state.hoverNode || he !== state.hoverEdge) {
        state.hoverNode = hn;
        state.hoverEdge = he;
        canvas.style.cursor = (hn || he) ? 'pointer' : 'grab';
        if (hn) {
          var tip = hn.name + '（' + (hn.type_label || hn.type) + ' · ' + (hn.deg || 0) + '条关联' + (hn.is_bridge ? ' · 跨公司桥梁' : '') + '）';
          if (hn.summary) tip += '：' + hn.summary.slice(0, 65);
          updateHint(tip);
        } else if (he) {
          var u = state.nodeById[he.source], v = state.nodeById[he.target];
          var etip = (u ? u.name : he.source) + ' → ' + (v ? v.name : he.target) + ' [' + he.type_label + ']';
          if (he.percent != null) etip += ' ' + he.percent + '%';
          if (he.label) etip += ' · ' + he.label;
          updateHint(etip + '（点击查看关系证据）');
        } else {
          updateHint('');
        }
        draw();
      }
    });

    canvas.addEventListener('pointerup', function (e) {
      var wasMoved = moved > 5;
      dragNode = null; panning = false;
      stage.classList.remove('is-panning');
      if (wasMoved) return;
      var rect = canvas.getBoundingClientRect();
      var w = screenToWorld(e.clientX - rect.left, e.clientY - rect.top);
      var hn = hitNode(w.x, w.y);
      if (hn) {
        // Shift + 点击：两点最短路径追踪
        if (e.shiftKey) {
          if (!state.pathStart) {
            state.pathStart = hn;
            state.pathNodes = null; state.pathEdges = null;
            state.pathInfo = '路径起点：' + hn.name + '（请 Shift+点击 另一个节点计算穿透链路）';
            updateHint(state.pathInfo);
            draw();
          } else {
            var a = state.pathStart, b = hn;
            state.pathStart = null;
            var purl = '/api/graph/path?from=' + encodeURIComponent(a.id) + '&to=' + encodeURIComponent(b.id) +
              (companyCode ? '&company=' + encodeURIComponent(companyCode) : '');
            fetch(purl).then(function (r) { return r.json(); })
              .then(function (res) { showPath(res, a.name, b.name); });
          }
          return;
        }
        // 单击节点 → 右侧检查器抽屉
        if (hn.eid && window.openEntityInspector && window.openEntityInspector(hn.eid)) return;
        if (window.openAtlasNodeInspector) {
          window.openAtlasNodeInspector(hn, function () { expandNode(hn); });
        }
        return;
      }
      var he = hitEdge(w.x, w.y);
      if (he && window.openEdgeInspector) {
        window.openEdgeInspector(he, state.nodeById[he.source], state.nodeById[he.target]);
        return;
      }
      // 点击空白处清除路径高亮
      if (state.pathNodes || state.pathStart) {
        state.pathStart = null; state.pathNodes = null; state.pathEdges = null; state.pathInfo = '';
        updateHint('');
        draw();
      }
    });

    // 双击节点：动态拉取并展开全库 1 跳邻居（渐进式探索大库）
    canvas.addEventListener('dblclick', function (e) {
      var rect = canvas.getBoundingClientRect();
      var w = screenToWorld(e.clientX - rect.left, e.clientY - rect.top);
      var hn = hitNode(w.x, w.y);
      if (!hn) return;
      if (scope === 'atlas') expandNode(hn);
      else window.location.href = '/entity?name=' + encodeURIComponent(hn.name);
    });

    // 通用并图：把后端返回的节点/边并入画布（声明缺失节点缺失边缺省的合并逻辑）
    function mergeGraphData(nodes, edges, anchor) {
      var addedN = 0, addedE = 0;
      var edgeIds = {};
      state.edges.forEach(function (e) { edgeIds[e.id] = true; });
      var baseX = anchor ? anchor.x : 0;
      var baseY = anchor ? anchor.y : 0;
      (nodes || []).forEach(function (nd, i) {
        if (!state.nodeById[nd.id]) {
          var a = 2 * Math.PI * i / Math.max((nodes || []).length, 1);
          nd.x = baseX + 130 * Math.cos(a);
          nd.y = baseY + 130 * Math.sin(a);
          nd._i = state.nodes.length;
          state.nodes.push(nd);
          state.nodeById[nd.id] = nd;
          addedN++;
        }
      });
      (edges || []).forEach(function (ed) {
        if (!edgeIds[ed.id] && state.nodeById[ed.source] && state.nodeById[ed.target]) {
          state.edges.push(ed);
          edgeIds[ed.id] = true;
          addedE++;
        }
      });
      if (addedN || addedE) computeCurveOffsets();
      return { addedN: addedN, addedE: addedE };
    }

    function showPath(res, aName, bName) {
      if (!res || !res.found) {
        state.pathNodes = null; state.pathEdges = null;
        state.pathInfo = '未找到 ' + aName + ' 与 ' + bName + ' 之间的 6 跳内路径';
        updateHint(state.pathInfo);
        draw();
        return false;
      }
      mergeGraphData(res.nodes, res.edges, state.nodeById[res.node_ids[0]] || null);
      var pn = {}, pe = {};
      res.node_ids.forEach(function (id) { pn[id] = true; });
      (res.edge_ids || []).forEach(function (id) { pe[id] = true; });
      state.pathNodes = pn; state.pathEdges = pe;
      state.pathInfo = '路径：' + aName + ' ⇄ ' + bName + '（' + res.hops + ' 跳' +
        (res.effective_percent != null ? ' · 累计穿透约 ' + res.effective_percent + '%' : '') + ' · 点空白处清除）';
      updateHint(state.pathInfo);
      draw();
      return true;
    }

    // 显式查关系栏：主体 A ⇄ 主体 B（自动解析简称、并图缺失节点、高亮全路径）
    var pfWrap = panel.querySelector('.net-pathfinder');
    if (pfWrap) {
      var pfA = pfWrap.querySelector('.pf-a');
      var pfB = pfWrap.querySelector('.pf-b');
      var pfGo = pfWrap.querySelector('.pf-go');
      var pfStatus = pfWrap.querySelector('.pf-status');
      var setPfStatus = function (t) { if (pfStatus) pfStatus.textContent = t; };
      var resolveName = function (raw) {
        return fetch('/api/graph/resolve?q=' + encodeURIComponent(raw))
          .then(function (r) { return r.json(); })
          .then(function (res) {
            if (res.found && res.candidates && res.candidates.length) return res.candidates[0].name;
            return null;
          });
      };
      var centerOn = function (n) {
        if (!n) return;
        state.scale = Math.max(state.scale, 1.05);
        state.tx = state.w / 2 - n.x * state.scale;
        state.ty = state.h / 2 - n.y * state.scale;
        draw();
      };
      var runPathfinder = function () {
        var aRaw = (pfA && pfA.value || '').trim();
        var bRaw = (pfB && pfB.value || '').trim();
        if (!aRaw || !bRaw) { setPfStatus('请输入两个主体名'); return; }
        setPfStatus('解析主体中…');
        Promise.all([resolveName(aRaw), resolveName(bRaw)]).then(function (names) {
          var aName = names[0], bName = names[1];
          if (!aName || !bName) {
            var miss = [];
            if (!aName) miss.push('「' + aRaw + '」');
            if (!bName) miss.push('「' + bRaw + '」');
            setPfStatus('未匹配到 ' + miss.join('、') + '，换个名称试试');
            return;
          }
          setPfStatus('A=' + aName + ' · B=' + bName + '，计算路径…');
          var purl = '/api/graph/path?from=' + encodeURIComponent('ent:' + aName) +
            '&to=' + encodeURIComponent('ent:' + bName);
          return fetch(purl).then(function (r) { return r.json(); }).then(function (res) {
            var ok = showPath(res, aName, bName);
            if (ok) {
              centerOn(state.nodeById['ent:' + aName]);
              setPfStatus('已找到 ' + res.hops + ' 跳路径' +
                (res.effective_percent != null ? ' · 穿透约 ' + res.effective_percent + '%' : ''));
            } else {
              setPfStatus('6 跳内未连通');
            }
          });
        }).catch(function () { setPfStatus('路径计算失败，请重试'); });
      };
      if (pfGo) pfGo.addEventListener('click', runPathfinder);
      [pfA, pfB].forEach(function (inp) {
        if (inp) inp.addEventListener('keydown', function (e) {
          if (e.key === 'Enter') { e.preventDefault(); runPathfinder(); }
        });
      });
    }

    // data-focus 深链：/atlas?focus=主体名 → 加载后自动搜索定位
    var focusName = (panel.getAttribute('data-focus') || '').trim();
    var focusApplied = false;
    function applyFocus() {
      if (!focusName || focusApplied || !state.nodes.length) return;
      var target = state.nodeById['ent:' + focusName] ||
        state.nodes.find(function (n) { return n.name === focusName; }) ||
        (focusName.length >= 4 ? state.nodes.find(function (n) {
          return n.name.indexOf(focusName) !== -1 || focusName.indexOf(n.name) !== -1;
        }) : null);
      if (!target) return;
      focusApplied = true;
      state.searchKw = target.name;
      if (searchInput) searchInput.value = target.name;
      state.scale = Math.max(state.scale, 1.05);
      state.tx = state.w / 2 - target.x * state.scale;
      state.ty = state.h / 2 - target.y * state.scale;
      if (!state.pathNodes) {
        state.pathInfo = '已聚焦：' + target.name + ' · 双击异步展开全库邻居';
        updateHint(state.pathInfo);
      }
      draw();
    }

    function expandNode(hn) {
      updateHint('正在从全库展开 ' + hn.name + ' 的跨公司关联…');
      fetch('/api/graph/expand?name=' + encodeURIComponent(hn.name))
        .then(function (r) { return r.json(); })
        .then(function (data) {
          var st2 = mergeGraphData(data.nodes, data.edges, hn);
          updateHint(st2.addedN || st2.addedE
            ? ('已展开 +' + st2.addedN + ' 个主体、+' + st2.addedE + ' 条关联')
            : (hn.name + ' 的全部关联已在画布中'));
          draw();
        });
    }

    canvas.addEventListener('wheel', function (e) {
      if (!e.ctrlKey && !e.metaKey && !panel.classList.contains('is-fullscreen')) return;
      e.preventDefault();
      var rect = canvas.getBoundingClientRect();
      var sx = e.clientX - rect.left, sy = e.clientY - rect.top;
      var factor = e.deltaY < 0 ? 1.14 : 0.87;
      var ns = Math.max(0.18, Math.min(4.0, state.scale * factor));
      state.tx = sx - (sx - state.tx) * (ns / state.scale);
      state.ty = sy - (sy - state.ty) * (ns / state.scale);
      state.scale = ns;
      draw();
    }, { passive: false });

    // 工具栏按钮绑定
    panel.querySelectorAll('[data-layout]').forEach(function (btn) {
      btn.addEventListener('click', function () {
        panel.querySelectorAll('[data-layout]').forEach(function (b) { b.classList.remove('active'); });
        btn.classList.add('active');
        applyLayout(btn.getAttribute('data-layout'));
      });
    });

    panel.querySelectorAll('[data-hops]').forEach(function (btn) {
      btn.addEventListener('click', function () {
        panel.querySelectorAll('[data-hops]').forEach(function (b) { b.classList.remove('active'); });
        btn.classList.add('active');
        state.hops = parseInt(btn.getAttribute('data-hops'), 10) || 1;
        draw();
      });
    });

    var bIn = panel.querySelector('[data-net-zoom="in"]');
    var bOut = panel.querySelector('[data-net-zoom="out"]');
    var bFit = panel.querySelector('[data-net-zoom="reset"]');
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
      var ns = Math.max(0.18, state.scale / 1.25);
      state.tx = state.w / 2 - (state.w / 2 - state.tx) * (ns / state.scale);
      state.ty = state.h / 2 - (state.h / 2 - state.ty) * (ns / state.scale);
      state.scale = ns; draw();
    });
    if (bFit) bFit.addEventListener('click', fitView);
    if (bFull) bFull.addEventListener('click', function () {
      panel.classList.toggle('is-fullscreen');
      bFull.textContent = panel.classList.contains('is-fullscreen') ? '退出全屏' : '全屏';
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

    if (searchInput) {
      searchInput.addEventListener('input', function () {
        state.searchKw = searchInput.value.trim();
        var kw = state.searchKw.toLowerCase();
        if (kw) {
          var hit = state.nodes.find(function (n) { return n.name.toLowerCase().indexOf(kw) !== -1; });
          if (hit) {
            state.scale = Math.max(state.scale, 1.05);
            state.tx = state.w / 2 - hit.x * state.scale;
            state.ty = state.h / 2 - hit.y * state.scale;
          }
        }
        draw();
      });
    }

    function buildFilterButtons(data) {
      if (relFilterWrap && data.rel_types) {
        var html = '<button type="button" class="active" data-rt="">全部关系</button>';
        data.rel_types.forEach(function (rt) {
          html += '<button type="button" data-rt="' + rt.id + '">' + rt.label + ' (' + rt.count + ')</button>';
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
        var chtml = '<button type="button" class="active" data-co="">全部公司</button>';
        data.companies.forEach(function (c) {
          chtml += '<button type="button" data-co="' + c.code.split('.')[0] + '">' + c.title + '</button>';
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
        computeCurveOffsets();
        buildFilterButtons(data);
        if (statusEl && data.stats) {
          var st = data.stats;
          statusEl.textContent = '当前画布 ' + st.loaded_nodes + ' 节点 / ' + st.loaded_edges + ' 边（全库 ' +
            st.total_companies + ' 家公司 · ' + st.total_entities + ' 主体 · 跨公司桥梁 ' + st.bridges + ' 个）';
        }
        applyLayout(state.layout);
        applyFocus();
      }).catch(function () {
        if (statusEl) statusEl.textContent = '图谱数据加载失败';
      });
    }

    window.addEventListener('dossier-theme-change', function () {
      state.palette = readPalette();
      draw();
    });
    if ('ResizeObserver' in window) {
      new ResizeObserver(resize).observe(stage);
    } else {
      window.addEventListener('resize', resize);
    }
    resize();
    loadGraph();
  }

  document.addEventListener('DOMContentLoaded', function () {
    document.querySelectorAll('.graph-canvas-panel').forEach(initGraphPanel);
  });
})();
