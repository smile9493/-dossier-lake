/* app.js — dossier-lake 零依赖交互引擎：多主题 / 全息检查器抽屉 / 可拖拽缩放图谱 / Cmd+K 命令面板 / 事实筛选 / 对比栏 */
(function () {
  var THEMES = [
    { id: 'forest', name: '松烟纸绿', bg: '#f7f8f3', dot: '#173c35' },
    { id: 'ivory', name: '象牙金融', bg: '#faf6f0', dot: '#8c2d3b' },
    { id: 'cobalt', name: '藏蓝档案', bg: '#f4f7fb', dot: '#1d63b8' },
    { id: 'obsidian', name: '暗夜情报', bg: '#0d1312', dot: '#34d399' },
    { id: 'ink', name: '宣纸朱砂', bg: '#f9f8f4', dot: '#b9382c' }
  ];

  function esc(s) {
    return String(s == null ? '' : s)
      .replace(/&/g, '&amp;').replace(/</g, '&lt;')
      .replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  }

  /* ── 1. 主题系统 ───────────────────────────────────────────── */
  function applyTheme(id) {
    var valid = THEMES.some(function (t) { return t.id === id; }) ? id : 'forest';
    document.documentElement.setAttribute('data-theme', valid);
    try { localStorage.setItem('dossier-theme', valid); } catch (e) {}
    document.querySelectorAll('.swatch').forEach(function (btn) {
      btn.classList.toggle('active', btn.getAttribute('data-theme-id') === valid);
    });
    var cur = THEMES.find(function (t) { return t.id === valid; });
    var lbl = document.getElementById('theme-current-name');
    if (lbl && cur) lbl.textContent = cur.name;
    window.dispatchEvent(new Event('dossier-theme-change'));
  }

  document.querySelectorAll('.swatch').forEach(function (btn) {
    btn.addEventListener('click', function () {
      applyTheme(btn.getAttribute('data-theme-id'));
    });
  });
  applyTheme(document.documentElement.getAttribute('data-theme') || 'forest');

  /* ── 2. 侧栏滚动高亮 ───────────────────────────────────────── */
  var navLinks = Array.prototype.slice.call(document.querySelectorAll('.sidebar nav a[href^="#"]'));
  if (navLinks.length > 1 && 'IntersectionObserver' in window) {
    var setActive = function (id) {
      navLinks.forEach(function (a) { a.classList.toggle('active', a.getAttribute('href') === '#' + id); });
    };
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { if (en.isIntersecting) setActive(en.target.id); });
    }, { rootMargin: '-18% 0px -70% 0px', threshold: 0 });
    navLinks.forEach(function (a) {
      var el = document.getElementById(a.getAttribute('href').slice(1));
      if (el) io.observe(el);
    });
  }

  /* ── 3. 全息检查器抽屉（实体 / 来源） ───────────────────────── */
  var dossierData = null;
  var dataEl = document.getElementById('dossier-data');
  if (dataEl) {
    try { dossierData = JSON.parse(dataEl.textContent || '{}'); } catch (e) { dossierData = null; }
  }
  var drawer = document.getElementById('inspector-drawer');
  var backdrop = document.getElementById('drawer-backdrop');
  var drawerEyebrow = document.getElementById('drawer-eyebrow');
  var drawerTitle = document.getElementById('drawer-title');
  var drawerBody = document.getElementById('drawer-body');
  var drawerFoot = document.getElementById('drawer-foot');

  function closeDrawer() {
    if (!drawer) return;
    drawer.classList.remove('open');
    if (backdrop) backdrop.classList.remove('open');
  }

  function openDrawer(eyebrow, title, bodyHtml, footHtml) {
    if (!drawer) return;
    drawerEyebrow.innerHTML = eyebrow;
    drawerTitle.textContent = title;
    drawerBody.innerHTML = bodyHtml;
    drawerFoot.innerHTML = footHtml || '';
    drawer.classList.add('open');
    if (backdrop) backdrop.classList.add('open');
    drawerBody.scrollTop = 0;
  }

  var closeBtn = document.getElementById('drawer-close');
  if (closeBtn) closeBtn.addEventListener('click', closeDrawer);
  if (backdrop) backdrop.addEventListener('click', closeDrawer);

  function renderSourcePills(ids) {
    if (!ids || !ids.length) return '';
    return '<div class="tl-refs">' + ids.map(function (sid) {
      return '<button type="button" class="type-tag" data-inspect-source="' + esc(sid) + '">' + esc(sid) + '</button>';
    }).join('') + '</div>';
  }

  function openEntityInspector(eid) {
    if (!dossierData || !dossierData.entities || !dossierData.entities[eid]) return false;
    var ent = dossierData.entities[eid];
    var parts = [];
    if (ent.summary) {
      parts.push('<div><div class="drawer-sec-title">主体摘要</div><p style="font-size:13.5px;line-height:1.8">' + esc(ent.summary) + '</p></div>');
    }
    if (ent.aliases && ent.aliases.length) {
      parts.push('<div><div class="drawer-sec-title">别名 / 简称</div><div class="tl-refs">' +
        ent.aliases.map(function (a) { return '<span class="entity-chip">' + esc(a) + '</span>'; }).join('') + '</div></div>');
    }
    if (ent.fields && ent.fields.length) {
      var kv = ent.fields.map(function (f) {
        return '<div class="kv-item"><div class="kv-label">' + esc(f.label || '') + '</div>' +
          '<div class="kv-val">' + esc(f.value || '') + '</div>' + renderSourcePills(f.sources) + '</div>';
      }).join('');
      parts.push('<div><div class="drawer-sec-title">结构化属性（FIELDS）</div><div class="kv-list">' + kv + '</div></div>');
    }
    var rels = (dossierData.relationships || []).filter(function (r) { return r.from === eid || r.to === eid; });
    if (rels.length) {
      var rhtml = rels.map(function (r) {
        var isOut = r.from === eid;
        var otherId = isOut ? r.to : r.from;
        var other = (dossierData.entities && dossierData.entities[otherId]) || { name: otherId };
        var arrow = isOut ? '→ ' : '← ';
        var pct = r.percent != null && r.percent !== '' ? ' · <strong>' + esc(r.percent) + '%</strong>' : '';
        return '<div class="drawer-rel-item">' +
          '<div style="display:flex;align-items:center;gap:6px;flex-wrap:wrap">' +
          '<span class="type-tag">' + esc(r.type || '') + '</span>' +
          '<span>' + arrow + '<button type="button" class="inspect-link" data-inspect-entity="' + esc(otherId) + '">' + esc(other.name) + '</button>' + pct + '</span>' +
          '</div>' +
          (r.label ? '<div class="muted" style="font-size:11.5px">' + esc(r.label) + '</div>' : '') +
          '</div>';
      }).join('');
      parts.push('<div><div class="drawer-sec-title">当前档案关联（' + rels.length + ' 条 · 点击可继续穿透）</div><div class="drawer-rels">' + rhtml + '</div></div>');
    }
    var foot = '<a class="primary" href="/entity?name=' + encodeURIComponent(ent.name) + '">跨公司反查此主体 ↗</a>';
    openDrawer('实体档案 <span>' + esc(ent.type_label || ent.type || '') + '</span>', ent.name, parts.join(''), foot);
    return true;
  }

  function openSourceInspector(sid) {
    if (!dossierData || !dossierData.sources || !dossierData.sources[sid]) return false;
    var s = dossierData.sources[sid];
    var parts = [];
    var meta = [s.publisher, s.kind, s.published_at].filter(Boolean).map(function (x) {
      return '<span class="type-tag">' + esc(x) + '</span>';
    }).join('');
    if (meta) parts.push('<div class="tl-refs">' + meta + '</div>');
    if (s.locator) {
      parts.push('<div class="kv-item"><div class="kv-label">定位（LOCATOR）</div><div class="kv-val">' + esc(s.locator) + '</div></div>');
    }
    if (s.excerpt) {
      parts.push('<div><div class="drawer-sec-title">原文摘录</div><div class="kv-item"><div class="kv-val" style="white-space:pre-line">' + esc(s.excerpt) + '</div></div></div>');
    }
    if (!s.locator && !s.excerpt) {
      parts.push('<p class="muted">该来源仅记录标题与元数据，无额外摘录。</p>');
    }
    var foot = '<a class="secondary" href="#src-' + esc(sid) + '" onclick="document.getElementById(\'drawer-close\').click()">定位到页面来源 ↓</a>';
    if (s.url && /^https?:\/\//i.test(s.url)) {
      foot += '<a class="primary" href="' + esc(s.url) + '" target="_blank" rel="noopener">打开原始出处 ↗</a>';
    }
    openDrawer('证据来源 <span>' + esc(sid) + '</span>', s.title || sid, parts.join(''), foot);
    return true;
  }

  window.openEntityInspector = openEntityInspector;
  window.openSourceInspector = openSourceInspector;

  window.openEdgeInspector = function (edge, srcNode, tgtNode) {
    var sName = (srcNode && srcNode.name) || edge.source;
    var tName = (tgtNode && tgtNode.name) || edge.target;
    var parts = [];
    var kv = [
      { l: '起点主体', v: srcNode && srcNode.eid ? '<button type="button" class="inspect-link" data-inspect-entity="' + esc(srcNode.eid) + '">' + esc(sName) + '</button>' : esc(sName) },
      { l: '指向主体', v: tgtNode && tgtNode.eid ? '<button type="button" class="inspect-link" data-inspect-entity="' + esc(tgtNode.eid) + '">' + esc(tName) + '</button>' : esc(tName) },
      { l: '关系类型', v: '<span class="type-tag">' + esc(edge.type_label || edge.type || '') + '</span>' }
    ];
    if (edge.percent != null) kv.push({ l: '持股 / 权益比例', v: '<strong>' + esc(edge.percent) + '%</strong>' });
    if (edge.label) kv.push({ l: '口径标注', v: esc(edge.label) });
    if (edge.date) kv.push({ l: '日期', v: esc(edge.date) });
    if (edge.status) kv.push({ l: '状态', v: esc(edge.status) });
    parts.push('<div class="kv-list">' + kv.map(function (x) {
      return '<div class="kv-item"><div class="kv-label">' + x.l + '</div><div class="kv-val">' + x.v + '</div></div>';
    }).join('') + '</div>');
    if (edge.sources && edge.sources.length) {
      parts.push('<div><div class="drawer-sec-title">证据来源（点击查看摘录）</div>' + renderSourcePills(edge.sources) + '</div>');
    }
    var foot = '<a class="secondary" href="/entity?name=' + encodeURIComponent(sName) + '">反查起点 ↗</a>' +
      '<a class="primary" href="/entity?name=' + encodeURIComponent(tName) + '">反查指向 ↗</a>';
    openDrawer('关系事实 <span>' + esc(edge.type_label || edge.type || '') + '</span>', sName + ' → ' + tName, parts.join(''), foot);
  };

  window.openAtlasNodeInspector = function (node, onExpand) {
    var parts = [];
    if (node.summary) {
      parts.push('<div><div class="drawer-sec-title">主体摘要</div><p style="font-size:13.5px;line-height:1.8">' + esc(node.summary) + '</p></div>');
    }
    var cos = node.companies || (node.company_code ? [node.company_code] : []);
    if (cos.length) {
      parts.push('<div><div class="drawer-sec-title">所属建档公司（' + cos.length + ' 家）</div><div class="tl-refs">' +
        cos.map(function (c) {
          return '<a class="type-tag" href="/company/' + encodeURIComponent(c.split('.')[0]) + '">' + esc(c) + ' ↗</a>';
        }).join('') + '</div></div>');
    }
    var foot = '<button type="button" class="secondary" id="drawer-expand-btn">展开全库 1 跳邻居 ＋</button>' +
      '<a class="primary" href="/entity?name=' + encodeURIComponent(node.name) + '">跨公司反查 ↗</a>';
    openDrawer('全景主体 <span>' + esc(node.type_label || node.type || '') + (node.is_bridge ? ' · 跨公司桥梁' : '') + '</span>', node.name, parts.join(''), foot);
    var eb = document.getElementById('drawer-expand-btn');
    if (eb && onExpand) {
      eb.addEventListener('click', function () { onExpand(); closeDrawer(); });
    }
  };

  document.addEventListener('click', function (e) {
    var entBtn = e.target.closest('[data-inspect-entity]');
    if (entBtn && openEntityInspector(entBtn.getAttribute('data-inspect-entity'))) {
      e.preventDefault();
      return;
    }
    var srcBtn = e.target.closest('[data-inspect-source]');
    if (srcBtn && openSourceInspector(srcBtn.getAttribute('data-inspect-source'))) {
      e.preventDefault();
      return;
    }
  });

  /* ── 4. 交互式 SVG 关系图谱（拖拽节点 + 缩放平移 + 类型过滤） ── */
  document.querySelectorAll('.network-panel').forEach(function (panel) {
    var stage = panel.querySelector('.net-stage');
    var svg = panel.querySelector('svg');
    var vp = panel.querySelector('.net-viewport');
    var info = panel.querySelector('.net-hover-info');
    if (!stage || !svg || !vp) return;

    var nodes = Array.prototype.slice.call(svg.querySelectorAll('.net-node'));
    var edges = Array.prototype.slice.call(svg.querySelectorAll('.net-edge'));
    var edgeLabels = Array.prototype.slice.call(svg.querySelectorAll('.net-edge-label'));

    // 视图缩放与平移状态
    var scale = 1, tx = 0, ty = 0;
    function applyTransform() {
      vp.setAttribute('transform', 'translate(' + tx.toFixed(1) + ',' + ty.toFixed(1) + ') scale(' + scale.toFixed(3) + ')');
    }

    function clientToSvg(cx, cy) {
      var pt = svg.createSVGPoint();
      pt.x = cx; pt.y = cy;
      var ctm = vp.getScreenCTM();
      return ctm ? pt.matrixTransform(ctm.inverse()) : { x: 0, y: 0 };
    }

    // 节点坐标表（支持拖拽实时更新连线）
    var pos = {};
    nodes.forEach(function (n) {
      var idx = n.getAttribute('data-idx');
      var c = n.querySelector('circle');
      if (c) pos[idx] = { x: parseFloat(c.getAttribute('cx')), y: parseFloat(c.getAttribute('cy')), r: parseFloat(c.getAttribute('r')) || 6 };
    });

    function moveNode(idx, nx, ny) {
      var p = pos[idx];
      if (!p) return;
      p.x = nx; p.y = ny;
      var node = svg.querySelector('.net-node[data-idx="' + idx + '"]');
      if (node) {
        var c = node.querySelector('circle');
        var t = node.querySelector('text');
        if (c) { c.setAttribute('cx', nx.toFixed(1)); c.setAttribute('cy', ny.toFixed(1)); }
        if (t) {
          if (t.getAttribute('text-anchor') === 'middle') {
            t.setAttribute('x', nx.toFixed(1));
            t.setAttribute('y', (ny + p.r + 15).toFixed(1));
          } else {
            t.setAttribute('x', (nx + p.r + 5).toFixed(1));
            t.setAttribute('y', (ny + 4).toFixed(1));
          }
        }
      }
      edges.forEach(function (ed, i) {
        var u = ed.getAttribute('data-u'), v = ed.getAttribute('data-v');
        if (u === idx || v === idx) {
          var pu = pos[u], pv = pos[v];
          if (!pu || !pv) return;
          ed.setAttribute('x1', pu.x.toFixed(1)); ed.setAttribute('y1', pu.y.toFixed(1));
          ed.setAttribute('x2', pv.x.toFixed(1)); ed.setAttribute('y2', pv.y.toFixed(1));
          var lbl = edgeLabels[i];
          if (lbl && lbl.getAttribute('data-u') === u && lbl.getAttribute('data-v') === v) {
            lbl.setAttribute('x', ((pu.x + pv.x) / 2).toFixed(1));
            lbl.setAttribute('y', ((pu.y + pv.y) / 2 - 4).toFixed(1));
          }
        }
      });
    }

    // 工具栏缩放/复位
    var btnIn = panel.querySelector('[data-net-zoom="in"]');
    var btnOut = panel.querySelector('[data-net-zoom="out"]');
    var btnReset = panel.querySelector('[data-net-zoom="reset"]');
    if (btnIn) btnIn.addEventListener('click', function () { scale = Math.min(3, scale * 1.22); applyTransform(); });
    if (btnOut) btnOut.addEventListener('click', function () { scale = Math.max(0.45, scale / 1.22); applyTransform(); });
    if (btnReset) btnReset.addEventListener('click', function () { scale = 1; tx = 0; ty = 0; applyTransform(); });

    stage.addEventListener('wheel', function (e) {
      if (!e.ctrlKey && !e.metaKey && !e.shiftKey) return;
      e.preventDefault();
      var factor = e.deltaY < 0 ? 1.12 : 0.89;
      scale = Math.max(0.45, Math.min(3.2, scale * factor));
      applyTransform();
    }, { passive: false });

    // 拖拽节点或平移画布
    var dragNodeIdx = null, panning = false, startX = 0, startY = 0, origTx = 0, origTy = 0, moved = 0;

    stage.addEventListener('pointerdown', function (e) {
      if (e.button !== 0) return;
      var nEl = e.target.closest('.net-node');
      moved = 0;
      startX = e.clientX; startY = e.clientY;
      if (nEl) {
        dragNodeIdx = nEl.getAttribute('data-idx');
        e.preventDefault();
      } else {
        panning = true;
        origTx = tx; origTy = ty;
        stage.classList.add('is-panning');
      }
    });

    window.addEventListener('pointermove', function (e) {
      if (dragNodeIdx !== null) {
        moved += Math.abs(e.clientX - startX) + Math.abs(e.clientY - startY);
        var pt = clientToSvg(e.clientX, e.clientY);
        moveNode(dragNodeIdx, pt.x, pt.y);
      } else if (panning) {
        var vb = svg.viewBox.baseVal;
        var rect = svg.getBoundingClientRect();
        var ratio = (vb && rect.width) ? (vb.width / rect.width) : 1;
        tx = origTx + (e.clientX - startX) * ratio;
        ty = origTy + (e.clientY - startY) * ratio;
        applyTransform();
      }
    });

    window.addEventListener('pointerup', function () {
      dragNodeIdx = null;
      panning = false;
      stage.classList.remove('is-panning');
    });

    // 节点悬停聚焦 + 单击抽屉 / 双击跳转
    nodes.forEach(function (node) {
      node.addEventListener('mouseenter', function () {
        var idx = node.getAttribute('data-idx');
        stage.classList.add('is-hovering');
        var hot = {}; hot[idx] = true;
        edges.forEach(function (ed, i) {
          if (ed.classList.contains('is-hidden')) return;
          var u = ed.getAttribute('data-u'), v = ed.getAttribute('data-v');
          var hit = (u === idx || v === idx);
          ed.classList.toggle('is-hot', hit);
          if (edgeLabels[i]) edgeLabels[i].classList.toggle('is-hot', hit);
          if (hit) { hot[u] = true; hot[v] = true; }
        });
        nodes.forEach(function (n) { n.classList.toggle('is-hot', !!hot[n.getAttribute('data-idx')]); });
        if (info) info.textContent = node.getAttribute('data-tip') || '';
      });
      node.addEventListener('mouseleave', function () {
        stage.classList.remove('is-hovering');
        nodes.forEach(function (n) { n.classList.remove('is-hot'); });
        edges.forEach(function (ed) { ed.classList.remove('is-hot'); });
        edgeLabels.forEach(function (l) { l.classList.remove('is-hot'); });
        if (info) info.textContent = '';
      });
      node.addEventListener('click', function (e) {
        if (moved > 6) { e.preventDefault(); return; }
        var eid = node.getAttribute('data-eid');
        if (eid && openEntityInspector(eid)) {
          e.preventDefault();
        }
      });
      node.addEventListener('dblclick', function (e) {
        var href = node.getAttribute('href');
        if (href) { e.preventDefault(); window.location.href = href; }
      });
    });

    // 关系类型 / 公司过滤芯片
    var filterBtns = Array.prototype.slice.call(panel.querySelectorAll('.net-filters button'));
    filterBtns.forEach(function (btn) {
      btn.addEventListener('click', function () {
        filterBtns.forEach(function (b) { b.classList.remove('active'); });
        btn.classList.add('active');
        var relType = btn.getAttribute('data-rel-type');
        var coFilter = btn.getAttribute('data-co-filter');
        if (relType !== null) {
          var activeNodes = {};
          edges.forEach(function (ed, i) {
            var ok = !relType || ed.getAttribute('data-type') === relType;
            ed.classList.toggle('is-hidden', !ok);
            if (edgeLabels[i]) edgeLabels[i].classList.toggle('is-hidden', !ok);
            if (ok) { activeNodes[ed.getAttribute('data-u')] = true; activeNodes[ed.getAttribute('data-v')] = true; }
          });
          nodes.forEach(function (n) {
            n.classList.toggle('is-hidden', !!relType && !activeNodes[n.getAttribute('data-idx')]);
          });
        } else if (coFilter !== null) {
          edges.forEach(function (ed) {
            ed.classList.toggle('is-hidden', !!coFilter && ed.getAttribute('data-co') !== coFilter);
          });
          nodes.forEach(function (n) {
            n.classList.toggle('is-hidden', !!coFilter && n.getAttribute('data-co') !== coFilter);
          });
        }
      });
    });
  });

  /* ── 5. 事实核验台（Claims）筛选 ───────────────────────────── */
  var claimBtns = Array.prototype.slice.call(document.querySelectorAll('[data-claim-filter]'));
  if (claimBtns.length) {
    var claimCards = Array.prototype.slice.call(document.querySelectorAll('.claim-card'));
    claimBtns.forEach(function (btn) {
      btn.addEventListener('click', function () {
        claimBtns.forEach(function (b) { b.classList.remove('active'); });
        btn.classList.add('active');
        var k = btn.getAttribute('data-claim-filter');
        claimCards.forEach(function (c) {
          c.style.display = (!k || c.getAttribute('data-kind') === k) ? '' : 'none';
        });
      });
    });
  }

  /* ── 5.5 资料来源即时筛选 ─────────────────────────────────── */
  var sf = document.getElementById('source-filter');
  if (sf) {
    var scards = Array.prototype.slice.call(document.querySelectorAll('.source-card'));
    var scnt = document.getElementById('source-filter-count');
    sf.addEventListener('input', function () {
      var kw = sf.value.trim().toLowerCase();
      var shown = 0;
      scards.forEach(function (el) {
        var ok = !kw || el.textContent.toLowerCase().indexOf(kw) !== -1;
        el.style.display = ok ? '' : 'none';
        if (ok) shown++;
      });
      if (scnt) scnt.textContent = shown + ' / ' + scards.length + ' 条';
    });
  }

  /* ── 6. 公司清单即时过滤（关键词 + 双轨/桥梁胶囊）+ 多公司勾选对比栏 ── */
  var cf = document.getElementById('co-filter');
  if (cf) {
    var rows = Array.prototype.slice.call(document.querySelectorAll('#co-table tbody tr'));
    var cnt = document.getElementById('co-filter-count');
    var coTrack = 'all';
    var applyCoFilter = function () {
      var kw = cf.value.trim().toLowerCase();
      var shown = 0;
      rows.forEach(function (tr) {
        var okKw = !kw || tr.textContent.toLowerCase().indexOf(kw) !== -1;
        var okTrack = coTrack === 'all' ||
          (coTrack === 'bridge' ? tr.getAttribute('data-bridge') === '1'
                                : tr.getAttribute('data-kind') === coTrack);
        var ok = okKw && okTrack;
        tr.style.display = ok ? '' : 'none';
        if (ok) shown++;
      });
      if (cnt) cnt.textContent = (kw || coTrack !== 'all') ? ('筛选命中 ' + shown + ' / ' + rows.length + ' 家') : '';
    };
    cf.addEventListener('input', applyCoFilter);
    var trackBtns = Array.prototype.slice.call(document.querySelectorAll('#co-track-pills [data-track]'));
    trackBtns.forEach(function (btn) {
      btn.addEventListener('click', function () {
        trackBtns.forEach(function (b) { b.classList.remove('active'); });
        btn.classList.add('active');
        coTrack = btn.getAttribute('data-track');
        applyCoFilter();
      });
    });
  }

  /* ── 6.5 枢纽榜扩散雷达类型过滤 ─────────────────────────────── */
  var hubPills = Array.prototype.slice.call(document.querySelectorAll('#hub-kind-pills [data-hub-filter]'));
  if (hubPills.length) {
    var radarRows = Array.prototype.slice.call(document.querySelectorAll('#radar-table tbody tr'));
    hubPills.forEach(function (btn) {
      btn.addEventListener('click', function () {
        hubPills.forEach(function (b) { b.classList.remove('active'); });
        btn.classList.add('active');
        var k = btn.getAttribute('data-hub-filter');
        radarRows.forEach(function (tr) {
          tr.style.display = (k === 'all' || tr.getAttribute('data-hub-kind') === k) ? '' : 'none';
        });
      });
    });
  }
  var chks = Array.prototype.slice.call(document.querySelectorAll('.compare-chk'));
  var cmpBar = document.getElementById('compare-bar');
  var cmpLink = document.getElementById('compare-go');
  var cmpCount = document.getElementById('compare-count');
  if (chks.length && cmpBar && cmpLink) {
    var syncCompare = function () {
      var picked = chks.filter(function (c) { return c.checked; }).map(function (c) { return c.value; });
      if (picked.length > 3) {
        this.checked = false;
        picked = chks.filter(function (c) { return c.checked; }).map(function (c) { return c.value; });
      }
      cmpBar.classList.toggle('show', picked.length >= 2);
      if (cmpCount) cmpCount.textContent = '已选 ' + picked.length + ' 家';
      cmpLink.href = '/compare?codes=' + encodeURIComponent(picked.join(','));
    };
    chks.forEach(function (c) { c.addEventListener('change', syncCompare); });
  }

  /* ── 7. 命令面板（Cmd+K / Ctrl+K） ─────────────────────────── */
  var cmdModal = document.getElementById('cmd-modal');
  var cmdInput = document.getElementById('cmd-input');
  var cmdList = document.getElementById('cmd-list');
  var quickCache = null;
  var cmdItems = [];
  var cmdSel = 0;

  function loadQuick(cb) {
    if (quickCache) { cb(quickCache); return; }
    fetch('/api/quick').then(function (r) { return r.json(); }).then(function (d) {
      quickCache = d; cb(d);
    }).catch(function () { quickCache = { companies: [] }; cb(quickCache); });
  }

  function renderCmd(q) {
    var kw = (q || '').trim();
    var kl = kw.toLowerCase();
    var html = [];
    cmdItems = [];
    if (kw) {
      html.push('<div class="cmd-group">即时检索与问答</div>');
      var acts = [
        { label: '块检索：' + kw, sub: 'Hybrid + Rerank', run: function () { location.href = '/?q=' + encodeURIComponent(kw); } },
        { label: '按公司聚合：' + kw, sub: 'Company Search', run: function () { location.href = '/?q=' + encodeURIComponent(kw) + '&mode=company'; } },
        { label: '档案问答（带引用）：' + kw, sub: 'RAG Answer', run: function () { location.href = '/?q=' + encodeURIComponent(kw) + '&mode=answer'; } },
        { label: '跨公司主体反查：' + kw, sub: 'Entity Lookup', run: function () { location.href = '/entity?name=' + encodeURIComponent(kw); } }
      ];
      acts.forEach(function (a) {
        var idx = cmdItems.length; cmdItems.push(a);
        html.push('<button type="button" class="cmd-item" data-cmd-idx="' + idx + '"><span>' + esc(a.label) + '</span><small>' + esc(a.sub) + '</small></button>');
      });
    }
    var cos = ((quickCache && quickCache.companies) || []).filter(function (c) {
      return !kl || (c.code + ' ' + c.title).toLowerCase().indexOf(kl) !== -1;
    }).slice(0, 8);
    if (cos.length) {
      html.push('<div class="cmd-group">已建档公司</div>');
      cos.forEach(function (c) {
        var idx = cmdItems.length;
        cmdItems.push({ run: function () { location.href = '/company/' + encodeURIComponent(c.code.split('.')[0]); } });
        html.push('<button type="button" class="cmd-item" data-cmd-idx="' + idx + '"><span>' + esc(c.title) + '</span><small>' + esc(c.code) + '</small></button>');
      });
    }
    html.push('<div class="cmd-group">视图与导航</div>');
    [
      { label: '档案湖全景图谱（Atlas）', sub: '/atlas', url: '/atlas' },
      { label: '资本枢纽榜（跨档桥梁 / 扩散雷达）', sub: '/hubs', url: '/hubs' },
      { label: '跨公司主体反查', sub: '/entity', url: '/entity' },
      { label: '返回公司清单', sub: '/', url: '/' }
    ].forEach(function (n) {
      if (kl && (n.label + n.sub).toLowerCase().indexOf(kl) === -1) return;
      var idx = cmdItems.length;
      cmdItems.push({ run: function () { location.href = n.url; } });
      html.push('<button type="button" class="cmd-item" data-cmd-idx="' + idx + '"><span>' + esc(n.label) + '</span><small>' + esc(n.sub) + '</small></button>');
    });
    html.push('<div class="cmd-group">切换主题</div>');
    THEMES.forEach(function (t) {
      if (kl && (t.name + t.id + '主题theme').toLowerCase().indexOf(kl) === -1) return;
      var idx = cmdItems.length;
      cmdItems.push({ run: function () { applyTheme(t.id); closeCmd(); } });
      html.push('<button type="button" class="cmd-item" data-cmd-idx="' + idx + '"><span>主题：' + esc(t.name) + '</span><small>' + esc(t.id) + '</small></button>');
    });
    cmdList.innerHTML = html.join('');
    cmdSel = 0;
    highlightCmd();
  }

  function highlightCmd() {
    var btns = cmdList.querySelectorAll('.cmd-item');
    btns.forEach(function (b, i) { b.classList.toggle('selected', i === cmdSel); });
    if (btns[cmdSel]) btns[cmdSel].scrollIntoView({ block: 'nearest' });
  }

  function openCmd() {
    if (!cmdModal) return;
    cmdModal.classList.add('open');
    cmdInput.value = '';
    loadQuick(function () { renderCmd(''); });
    setTimeout(function () { cmdInput.focus(); }, 20);
  }
  function closeCmd() {
    if (cmdModal) cmdModal.classList.remove('open');
  }

  document.querySelectorAll('[data-open-cmd]').forEach(function (btn) {
    btn.addEventListener('click', openCmd);
  });
  if (cmdModal) {
    cmdModal.addEventListener('click', function (e) { if (e.target === cmdModal) closeCmd(); });
    cmdInput.addEventListener('input', function () { renderCmd(cmdInput.value); });
    cmdList.addEventListener('click', function (e) {
      var b = e.target.closest('.cmd-item');
      if (!b) return;
      var item = cmdItems[parseInt(b.getAttribute('data-cmd-idx'), 10)];
      if (item) item.run();
    });
  }

  document.addEventListener('keydown', function (e) {
    if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') {
      e.preventDefault();
      if (cmdModal && cmdModal.classList.contains('open')) closeCmd(); else openCmd();
      return;
    }
    if (e.key === 'Escape') {
      closeCmd();
      closeDrawer();
      return;
    }
    if (cmdModal && cmdModal.classList.contains('open')) {
      if (e.key === 'ArrowDown') { e.preventDefault(); cmdSel = Math.min(cmdItems.length - 1, cmdSel + 1); highlightCmd(); }
      else if (e.key === 'ArrowUp') { e.preventDefault(); cmdSel = Math.max(0, cmdSel - 1); highlightCmd(); }
      else if (e.key === 'Enter') { e.preventDefault(); if (cmdItems[cmdSel]) cmdItems[cmdSel].run(); }
      return;
    }
    if (e.key === '/' && !/INPUT|TEXTAREA|SELECT/.test((document.activeElement || {}).tagName || '')) {
      var box = document.querySelector('.searchbar input');
      if (box) { e.preventDefault(); box.focus(); box.select(); }
      else { e.preventDefault(); openCmd(); }
    }
  });
})();
