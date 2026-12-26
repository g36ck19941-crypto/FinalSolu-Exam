/**
 * FinalSolu Blackboard Ultra PDF Batch Downloader v3.0
 * ----------------------------------------------------
 * Key v3 fixes for University of Aberdeen MyAberdeen (abdn.blackboard.com):
 *   1. STRICTLY rejects Blackboard Ultra SPA HTML preview URLs (/ultra/..., viewUrl)
 *      so it NEVER saves 97.6KB "<!doctype html>" shells as fake .pdf files!
 *   2. STRICT binary verification before saving: checks Content-Type AND magic bytes
 *      ("%PDF-" for PDFs, rejecting any "<!doctype" / "<html") across prioritized
 *      candidate URLs (/attachments/.../download -> /bbcswebdav/... -> permanentUrl).
 *   3. Deep recursive traversal of folders, learning modules, AND Ultra Document pages
 *      (like "Lectures" inside Day 1..Day 10), fetching /children AND /attachments for
 *      every leaf block so Day 1-5 & all Practical_1..10 PDFs are captured completely.
 *   4. Multi-course picker from the big Courses page + auto-expand + Ultra "..." card fallback.
 */
(function () {
  'use strict';

  const PANEL_ID = 'finalsolu-bb-downloader-panel';
  const existing = document.getElementById(PANEL_ID);
  if (existing) {
    existing.style.display = 'flex';
    return;
  }

  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

  function sanitizeName(name) {
    return String(name || 'file')
      .replace(/[\\/:*?"<>|\r\n]+/g, '_')
      .replace(/\s+/g, ' ')
      .trim();
  }

  function getExt(name) {
    const m = String(name || '').toLowerCase().match(/\.([a-z0-9]{1,6})(?:$|\?|#)/);
    return m ? '.' + m[1] : '';
  }

  function isPdfLike(item) {
    return (
      item.ext === '.pdf' ||
      String(item.mimeType || '').toLowerCase().includes('pdf') ||
      /\.pdf(\?|$)/i.test(item.fileName || '')
    );
  }

  // Reject Ultra SPA preview routes that return 97.6KB <!doctype html> shells!
  function isSpaPreviewUrl(url) {
    if (!url || typeof url !== 'string') return true;
    return /\/ultra\/courses\/|\/ultra\/course|\/webapps\/blackboard\/execute\/content\/file\?cmd=view/i.test(url);
  }

  // Score candidate download URLs (higher = more likely true raw binary stream)
  function urlPriority(url) {
    if (!url || isSpaPreviewUrl(url)) return -1;
    if (/\/attachments\/[^/]+\/download/i.test(url)) return 100;
    if (/\/bbcswebdav\//i.test(url)) return 90;
    if (/\/download(\?|$)/i.test(url)) return 80;
    if (/xid-/i.test(url)) return 75;
    if (/\.(pdf|pptx?|docx?|zip)(\?|$)/i.test(url)) return 60;
    return 10;
  }

  function toAbsUrl(raw) {
    if (!raw || typeof raw !== 'string') return '';
    if (raw.startsWith('javascript:') || raw.startsWith('#') || raw.startsWith('mailto:')) return '';
    try {
      return new URL(raw, window.location.origin).href;
    } catch (e) {
      return '';
    }
  }

  function getCookie(name) {
    const m = document.cookie.match(new RegExp('(?:^|;\\s*)' + name + '=([^;]+)'));
    return m ? decodeURIComponent(m[1]) : '';
  }

  function getAuthHeaders() {
    const headers = { Accept: 'application/json' };
    const xsrf =
      getCookie('xsrf') ||
      getCookie('XSRF-TOKEN') ||
      getCookie('bb_xsrf') ||
      (document.querySelector('meta[name="xsrf-token"]')?.getAttribute('content') || '');
    if (xsrf) {
      headers['X-Blackboard-Xsrf'] = xsrf;
      headers['X-XSRF-TOKEN'] = xsrf;
    }
    return headers;
  }

  function detectIdsFromUrl() {
    const url = window.location.href;
    let courseId = null;
    let contentId = null;
    const cm = url.match(/\/courses\/(_\d+_\d+)/i) || url.match(/[?&]course_id=(_\d+_\d+)/i);
    if (cm) courseId = cm[1];
    const dm =
      url.match(/\/(?:document|file|contents|content|item|module|folder)\/(_\d+_\d+)/i) ||
      url.match(/[?&]content_id=(_\d+_\d+)/i);
    if (dm) contentId = dm[1];
    return { courseId, contentId };
  }

  async function apiGet(url, diag) {
    const res = await fetch(url, {
      credentials: 'include',
      headers: getAuthHeaders(),
    });
    if (diag && diag.length < 250) diag.push(`${res.status} ${url.replace(window.location.origin, '')}`);
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const ct = (res.headers.get('content-type') || '').toLowerCase();
    if (ct.includes('text/html')) throw new Error('Got HTML instead of JSON');
    return res.json();
  }

  async function fetchAllPages(firstUrl, diag) {
    const all = [];
    let nextUrl = firstUrl;
    let guard = 0;
    while (nextUrl && guard < 40) {
      guard++;
      const data = await apiGet(nextUrl, diag);
      if (Array.isArray(data.results)) all.push(...data.results);
      else if (Array.isArray(data.children)) all.push(...data.children);
      else if (Array.isArray(data.items)) all.push(...data.items);
      else if (Array.isArray(data)) all.push(...data);
      const next = data.paging && data.paging.nextPage;
      nextUrl = next ? toAbsUrl(next) : null;
    }
    return all;
  }

  // ===== Smart Item Registry (merges candidate URLs by priority, NEVER lets bad URL block good URL) =====
  class FileRegistry {
    constructor() {
      this.byKey = new Map(); // normalized (folder + fileName) or attachment key -> item
      this.items = [];
    }

    register({ keyHint, folder, fileName, ext, mimeType, url, mode, menuBtn, source, channel }) {
      const cleanName = sanitizeName(fileName || 'document.pdf');
      const cleanFolder = folder || '根目录';
      const resolvedExt = ext || getExt(cleanName) || (String(mimeType || '').includes('pdf') ? '.pdf' : '');
      const finalName = getExt(cleanName) ? cleanName : (resolvedExt ? cleanName + resolvedExt : cleanName);
      const resolvedChannel = channel || (
        mode === 'ui_click' ? 'ui_click'
          : (/\/attachments\/[^/]+\/download/i.test(url || '') ? 'attachment' : 'webdav')
      );

      // Ignore URL-mode items whose URL is a known SPA HTML preview wrapper
      if (mode !== 'ui_click') {
        if (!url || isSpaPreviewUrl(url)) return;
      }

      const normKey = keyHint || `${cleanFolder.toLowerCase()}::${finalName.toLowerCase()}`;
      let existing = this.byKey.get(normKey);

      // Also match by exact fileName if same file discovered with a better attachment URL
      if (!existing && mode !== 'ui_click') {
        const sameName = this.items.find(
          (it) => it.fileName.toLowerCase() === finalName.toLowerCase() &&
                  (it.folder === cleanFolder || it.folder === '根目录' || cleanFolder === '根目录')
        );
        if (sameName) existing = sameName;
      }

      if (existing) {
        if (cleanFolder !== '根目录' && existing.folder === '根目录') existing.folder = cleanFolder;
        if (mimeType && !existing.mimeType) existing.mimeType = mimeType;
        if (menuBtn && !existing.menuBtn) existing.menuBtn = menuBtn;
        if (resolvedChannel === 'attachment') existing.channel = 'attachment';
        if (url && !existing.candidateUrls.includes(url)) {
          existing.candidateUrls.push(url);
          existing.candidateUrls.sort((a, b) => urlPriority(b) - urlPriority(a));
          existing.url = existing.candidateUrls[0];
          existing.mode = 'url';
          if (existing.channel === 'attachment') existing.source = source && source.includes('附件') ? source : existing.source;
          else existing.source = source || existing.source;
        }
        return;
      }

      const item = {
        id: 'f_' + this.items.length,
        folder: cleanFolder,
        fileName: finalName,
        ext: resolvedExt,
        mimeType: mimeType || '',
        url: url || '',
        candidateUrls: url ? [url] : [],
        mode: mode || 'url',
        channel: resolvedChannel,
        menuBtn: menuBtn || null,
        source: source || '课程文件',
        statusText: '',
      };
      this.byKey.set(normKey, item);
      this.items.push(item);
    }
  }

  function extractRealLinksFromHtml(htmlStr, folderPath, registry) {
    if (!htmlStr || typeof htmlStr !== 'string') return;
    try {
      const doc = new DOMParser().parseFromString(htmlStr, 'text/html');
      doc.querySelectorAll('a[href], iframe[src], embed[src], object[data]').forEach((el) => {
        const raw = el.getAttribute('href') || el.getAttribute('src') || el.getAttribute('data') || '';
        const absUrl = toAbsUrl(raw);
        if (!absUrl || isSpaPreviewUrl(absUrl)) return;
        const text = (el.textContent || '').trim();
        const isFile =
          /\/bbcswebdav\/|\/attachments\/[^/]+\/download|xid-|\.(pdf|pptx?|docx?|zip)(\?|$)/i.test(absUrl) ||
          /\.(pdf|pptx?|docx?)$/i.test(text);
        if (!isFile) return;

        let fn = /\.[a-z0-9]{2,5}$/i.test(text) ? text : '';
        if (!fn) {
          try {
            fn = decodeURIComponent(new URL(absUrl).pathname.split('/').pop() || '') || 'document.pdf';
          } catch (e) {
            fn = 'document.pdf';
          }
        }
        registry.register({
          folder: folderPath,
          fileName: fn,
          ext: getExt(fn) || (/\.pdf/i.test(absUrl + text) ? '.pdf' : ''),
          url: absUrl,
          mode: 'url',
          source: '文档内嵌直链',
        });
      });
    } catch (e) {}
  }

  // Deep JSON extractor that ONLY extracts genuine file download URLs (NEVER viewUrl or /ultra/!)
  function extractFilesFromJsonTree(obj, folderPath, registry, depth = 0) {
    if (!obj || depth > 10) return;
    if (typeof obj === 'string') {
      if (obj.includes('<') && (obj.includes('bbcswebdav') || obj.includes('xid-') || obj.includes('.pdf'))) {
        extractRealLinksFromHtml(obj, folderPath, registry);
      } else if (/^(\/|https?:\/\/).*(\/bbcswebdav\/|\/attachments\/[^/]+\/download)/i.test(obj)) {
        const absUrl = toAbsUrl(obj);
        if (absUrl && !isSpaPreviewUrl(absUrl)) {
          const tail = decodeURIComponent((absUrl.split('/').pop() || 'file.pdf').split('?')[0]);
          registry.register({
            folder: folderPath,
            fileName: tail,
            ext: getExt(tail) || (/\.pdf/i.test(absUrl) ? '.pdf' : ''),
            url: absUrl,
            mode: 'url',
            source: 'WebDAV直链',
          });
        }
      }
      return;
    }
    if (Array.isArray(obj)) {
      for (const el of obj) extractFilesFromJsonTree(el, folderPath, registry, depth + 1);
      return;
    }
    if (typeof obj !== 'object') return;

    // Prioritize downloadUrl & permanentUrl & bbFile.permanentUrl — EXPLICITLY exclude viewUrl!
    const rawCands = [
      obj.downloadUrl,
      obj.permanentUrl,
      obj.fileUrl,
      obj.file && obj.file.downloadUrl,
      obj.file && obj.file.permanentUrl,
      obj.file && obj.file.url,
      obj.bbFile && obj.bbFile.permanentUrl,
      obj.bbFile && obj.bbFile.downloadUrl,
    ].filter((u) => typeof u === 'string' && u.length > 3);

    for (const rawUrl of rawCands) {
      const absUrl = toAbsUrl(rawUrl);
      if (!absUrl || isSpaPreviewUrl(absUrl)) continue;
      const mime = obj.mimeType || (obj.file && obj.file.mimeType) || (obj.bbFile && obj.bbFile.mimeType) || '';
      const rawName =
        obj.fileName ||
        (obj.file && (obj.file.fileName || obj.file.name)) ||
        (obj.bbFile && (obj.bbFile.fileName || obj.bbFile.name)) ||
        obj.title ||
        decodeURIComponent((absUrl.split('/').pop() || 'document.pdf').split('?')[0]);
      if (/\/bbcswebdav\/|\/download|\/attachments\/|xid-|\.(pdf|pptx?|docx?|zip)/i.test(absUrl) || mime.includes('pdf') || /\.(pdf|pptx?|docx?)$/i.test(rawName)) {
        registry.register({
          folder: folderPath,
          fileName: rawName,
          ext: getExt(rawName) || (mime.includes('pdf') ? '.pdf' : ''),
          mimeType: mime,
          url: absUrl,
          mode: 'url',
          source: /bbcswebdav/i.test(absUrl) ? 'WebDAV直链' : 'Ultra文件对象',
        });
      }
    }

    const nextFolder = obj.title && typeof obj.title === 'string' && depth < 6
      ? (folderPath && !folderPath.endsWith(sanitizeName(obj.title)) ? `${folderPath} / ${sanitizeName(obj.title)}` : sanitizeName(obj.title))
      : folderPath;

    for (const key of Object.keys(obj)) {
      if (key === 'viewUrl' || key === 'launchUrl' || key === 'allyUrl') continue;
      extractFilesFromJsonTree(obj[key], nextFolder, registry, depth + 1);
    }
  }

  // ===== Discover Enrolled Courses (Big Courses Page) =====
  async function discoverCourses(diag) {
    const courses = [];
    const seen = new Set();
    const endpoints = [
      `${window.location.origin}/learn/api/v1/users/me/memberships?expand=course&limit=100`,
      `${window.location.origin}/learn/api/public/v1/users/me/courses?expand=course&limit=100`,
    ];
    for (const ep of endpoints) {
      try {
        const res = await fetchAllPages(ep, diag);
        for (const m of res) {
          const c = m.course || m;
          const id = c.id || m.courseId;
          const name = c.displayName || c.name || c.courseId || id;
          if (id && !seen.has(id)) {
            seen.add(id);
            courses.push({ id, name: sanitizeName(name) });
          }
        }
        if (courses.length) break;
      } catch (e) {}
    }
    document.querySelectorAll('a[href*="/courses/_"], [data-course-id^="_"]').forEach((el) => {
      const href = el.getAttribute('href') || '';
      const id = el.getAttribute('data-course-id') || (href.match(/\/courses\/(_\d+_\d+)/i) || [])[1];
      if (!id || seen.has(id)) return;
      seen.add(id);
      const text = (el.textContent || '').replace(/\s+/g, ' ').trim();
      courses.push({ id, name: sanitizeName(text || id) });
    });
    return courses;
  }

  // ===== Complete Recursive Course Scanner =====
  async function scanCourseViaApi(courseId, focusContentId, registry, onProgress, diag) {
    const origin = window.location.origin;
    const bases = [`${origin}/learn/api/v1`, `${origin}/learn/api/public/v1`];
    const workingBases = [];

    for (const base of bases) {
      try {
        const test = await fetch(`${base}/courses/${courseId}/contents?limit=3`, {
          credentials: 'include',
          headers: getAuthHeaders(),
        });
        diag.push(`PROBE ${test.status} ${base.replace(origin, '')}/courses/${courseId}/contents`);
        if (test.ok) workingBases.push(base);
      } catch (e) {}
    }
    const primaryBase = workingBases[0] || bases[0];

    const attachmentsChecked = new Set();
    const childrenCrawled = new Set();
    const detailFetched = new Set();

    async function fetchAttachments(contentId, folderPath, fallbackTitle) {
      if (!contentId || attachmentsChecked.has(contentId)) return;
      attachmentsChecked.add(contentId);

      // Try working API bases for official /attachments/{attId}/download binary endpoint
      for (const base of (workingBases.length ? workingBases : bases)) {
        try {
          const atts = await fetchAllPages(`${base}/courses/${courseId}/contents/${contentId}/attachments`, diag);
          for (const att of atts) {
            const dlUrl = `${base}/courses/${courseId}/contents/${contentId}/attachments/${att.id}/download`;
            const fn = att.fileName || fallbackTitle || 'attachment.pdf';
            registry.register({
              keyHint: `att_${att.id}`,
              folder: folderPath || '根目录',
              fileName: fn,
              ext: getExt(fn) || (String(att.mimeType || '').includes('pdf') ? '.pdf' : ''),
              mimeType: att.mimeType || '',
              url: dlUrl,
              mode: 'url',
              source: '官方附件流',
            });
          }
          if (atts.length) return;
        } catch (e) {}
      }
    }

    async function crawlContentNode(contentId, itemObj, parentPath, depth) {
      if (!contentId || depth > 9) return;
      const title = sanitizeName((itemObj && itemObj.title) || '');
      const curPath = title ? (parentPath && !parentPath.endsWith(title) ? `${parentPath} / ${title}` : title) : (parentPath || '根目录');

      if (itemObj) {
        extractFilesFromJsonTree(itemObj, parentPath || curPath, registry);
      }

      // 1) Fetch item detail if not yet fetched (Ultra Document pages often hide body/bbFile inside detail!)
      if (!detailFetched.has(contentId)) {
        detailFetched.add(contentId);
        try {
          const detail = await apiGet(`${primaryBase}/courses/${courseId}/contents/${contentId}`, diag);
          extractFilesFromJsonTree(detail, curPath, registry);
        } catch (e) {}
      }

      // 2) ALWAYS check /attachments for EVERY node (both Practical_1.pdf AND Ultra Document PDF blocks!)
      await fetchAttachments(contentId, parentPath || curPath, title);

      // 3) ALWAYS crawl /children for folders, modules, AND Ultra Document pages (like "Lectures" in Day 1..10!)
      if (!childrenCrawled.has(contentId)) {
        childrenCrawled.add(contentId);
        const handlerId = (itemObj && itemObj.contentHandler && itemObj.contentHandler.id) || '';
        // Only skip /children if item is explicitly an external link or plain LTI
        const skipChildren = /externallink|lti|blti/i.test(handlerId);
        if (!skipChildren) {
          onProgress(`深度遍历：${curPath} · 已发现 ${registry.items.length} 个真实下载项`);
          try {
            const children = await fetchAllPages(`${primaryBase}/courses/${courseId}/contents/${contentId}/children?limit=100`, diag);
            for (const ch of children) {
              if (ch && ch.id) {
                await crawlContentNode(ch.id, ch, curPath, depth + 1);
              }
            }
          } catch (e) {}
        }
      }
    }

    // 1) If currently inside an Ultra Document page (like "Lectures"), scan that contentId FIRST!
    if (focusContentId) {
      onProgress(`优先扫描当前打开的文档页 (${focusContentId})...`);
      await crawlContentNode(focusContentId, null, '当前页面', 0);
    }

    // 2) Crawl from root /contents (guaranteed full traversal of every top-level module & folder!)
    let rootDone = false;
    for (const base of (workingBases.length ? workingBases : bases)) {
      try {
        onProgress(`读取课程根目录 (${base.includes('public') ? 'public/v1' : 'v1'})...`);
        const rootItems = await fetchAllPages(`${base}/courses/${courseId}/contents?limit=100`, diag);
        if (rootItems.length) {
          rootDone = true;
          for (const item of rootItems) {
            if (item && item.id) {
              await crawlContentNode(item.id, item, '', 0);
            }
          }
          break;
        }
      } catch (e) {}
    }

    // 3) Also supplement via /outline in case hidden Ultra modules only appear there
    try {
      const outline = await apiGet(`${primaryBase}/courses/${courseId}/outline`, diag);
      extractFilesFromJsonTree(outline, '', registry);
      const ids = [];
      (function collectOutline(node, p) {
        if (!node) return;
        if (Array.isArray(node)) { node.forEach((n) => collectOutline(n, p)); return; }
        if (typeof node !== 'object') return;
        const cid = node.contentId || node.id;
        const t = sanitizeName(node.title || '');
        const cp = t ? (p ? `${p} / ${t}` : t) : p;
        if (cid && /^_\d+_\d+$/.test(cid) && !attachmentsChecked.has(cid)) {
          ids.push({ id: cid, title: t, path: cp });
        }
        if (Array.isArray(node.children)) collectOutline(node.children, cp);
        if (Array.isArray(node.results)) collectOutline(node.results, cp);
      })(outline, '');

      for (const n of ids) {
        await crawlContentNode(n.id, { id: n.id, title: n.title }, n.path, 0);
      }
    } catch (e) {}

    return rootDone || registry.items.length > 0;
  }

  // ===== Smart DOM Scanner (Real direct links + Ultra Document "..." File Cards) =====
  function findUltraFileCardsInDom(scopeRoot) {
    const root = scopeRoot || document;
    const cards = [];
    const seenButtons = new Set();
    const menuBtns = Array.from(
      root.querySelectorAll(
        'button[aria-label*="More options" i], button[aria-label*="更多选项"], button[aria-haspopup="menu"], button[aria-haspopup="true"], [data-analytics-id*="more-options"]'
      )
    );
    menuBtns.forEach((btn) => {
      if (seenButtons.has(btn) || btn.closest('#' + PANEL_ID)) return;
      let container = btn.parentElement;
      let matchedName = '';
      for (let up = 0; up < 7 && container && container !== root.parentElement; up++) {
        const txt = (container.innerText || container.textContent || '').replace(/\s+/g, ' ').trim();
        const m = txt.match(/([^\n\r]*?\.(?:pdf|pptx?|docx?|zip))/i);
        if (m && m[1].length < 180) {
          matchedName = m[1].trim();
          break;
        }
        container = container.parentElement;
      }
      if (!matchedName) return;
      seenButtons.add(btn);
      cards.push({
        fileName: sanitizeName(matchedName),
        ext: getExt(matchedName) || '.pdf',
        menuBtn: btn,
      });
    });
    return cards;
  }

  function extractContentIdFromElement(el) {
    if (!el) return null;
    const attrs = ['data-content-id', 'data-id', 'id', 'data-analytics-id', 'aria-controls'];
    for (const a of attrs) {
      const v = el.getAttribute && el.getAttribute(a);
      const m = v && v.match(/(_\d+_\d+)/);
      if (m) return m[1];
    }
    const inner = el.querySelector && el.querySelector('[data-content-id], [id*="_"], a[href*="_"]');
    if (inner) {
      for (const a of ['data-content-id', 'id', 'href']) {
        const v = inner.getAttribute(a);
        const m = v && v.match(/(_\d+_\d+)/);
        if (m) return m[1];
      }
    }
    return null;
  }

  function guessCardTitle(el) {
    if (!el) return '指定卡片';
    const heading = el.querySelector('h1, h2, h3, h4, [class*="title"], [class*="name"], button[aria-expanded]');
    const raw = (heading ? heading.innerText : el.innerText) || '指定卡片';
    const firstLine = raw.split(/\r?\n/).map((s) => s.trim()).find(Boolean) || '指定卡片';
    return sanitizeName(firstLine.slice(0, 60));
  }

  function scanViaDom(registry, scopeRoot, folderOverride) {
    const root = scopeRoot || document;
    const defaultFolder = folderOverride || (scopeRoot ? guessCardTitle(scopeRoot) : '当前页面');

    // Only capture REAL file links (NEVER /ultra/ SPA preview links!)
    root.querySelectorAll('a[href], iframe[src], embed[src]').forEach((el) => {
      if (el.closest('#' + PANEL_ID)) return;
      const href = el.href || el.src || '';
      if (!href || isSpaPreviewUrl(href)) return;
      const text = (el.textContent || '').trim();
      const looksLikeRealFile =
        /\/bbcswebdav\/|\/attachments\/[^/]+\/download|xid-/i.test(href) ||
        /\.(pdf|pptx?|docx?|zip)(\?|$)/i.test(href);
      if (!looksLikeRealFile) return;
      const fn = /\.(pdf|pptx?|docx?|zip)$/i.test(text)
        ? text
        : decodeURIComponent((href.split('/').pop() || 'file.pdf').split('?')[0]);
      registry.register({
        folder: defaultFolder,
        fileName: fn,
        ext: getExt(fn) || (/\.pdf/i.test(href + text) ? '.pdf' : ''),
        url: href,
        mode: 'url',
        source: scopeRoot ? '指定卡片直链' : '页面直链',
      });
    });

    // Ultra Document / Expanded Card "..." -> "Download original file" items
    const pageTitle = folderOverride || (scopeRoot ? guessCardTitle(scopeRoot) : (document.querySelector('h1, h2')?.textContent?.trim() || '当前文档页'));
    findUltraFileCardsInDom(root).forEach((c) => {
      registry.register({
        folder: pageTitle,
        fileName: c.fileName,
        ext: c.ext,
        mimeType: c.ext === '.pdf' ? 'application/pdf' : '',
        mode: 'ui_click',
        menuBtn: c.menuBtn,
        source: scopeRoot ? '指定卡片原文件' : '页面卡片(模拟点下载原文件)',
      });
    });
  }

  // Scan ONLY one specific contentId subtree via API (for a targeted expanded card!)
  async function scanTargetCardViaApi(courseId, cardContentId, cardTitle, registry, onProgress, diag) {
    if (!courseId || !cardContentId) return false;
    const origin = window.location.origin;
    const bases = [`${origin}/learn/api/v1`, `${origin}/learn/api/public/v1`];
    const workingBases = [];
    for (const base of bases) {
      try {
        const t = await fetch(`${base}/courses/${courseId}/contents/${cardContentId}`, {
          credentials: 'include',
          headers: getAuthHeaders(),
        });
        diag.push(`CARD_PROBE ${t.status} ${base.replace(origin, '')}/courses/${courseId}/contents/${cardContentId}`);
        if (t.ok) workingBases.push(base);
      } catch (e) {}
    }
    const primaryBase = workingBases[0] || bases[0];
    const seenAtt = new Set();
    const seenChild = new Set();

    async function walk(cid, itemObj, path, depth) {
      if (!cid || depth > 7) return;
      const t = sanitizeName((itemObj && itemObj.title) || '');
      const curPath = t ? (path && !path.endsWith(t) ? `${path} / ${t}` : t) : (path || cardTitle);
      if (itemObj) extractFilesFromJsonTree(itemObj, path || curPath, registry);
      try {
        const d = await apiGet(`${primaryBase}/courses/${courseId}/contents/${cid}`, diag);
        extractFilesFromJsonTree(d, curPath, registry);
      } catch (e) {}
      if (!seenAtt.has(cid)) {
        seenAtt.add(cid);
        for (const base of (workingBases.length ? workingBases : bases)) {
          try {
            const atts = await fetchAllPages(`${base}/courses/${courseId}/contents/${cid}/attachments`, diag);
            for (const att of atts) {
              const dlUrl = `${base}/courses/${courseId}/contents/${cid}/attachments/${att.id}/download`;
              registry.register({
                keyHint: `att_${att.id}`,
                folder: curPath,
                fileName: att.fileName || t || 'attachment.pdf',
                ext: getExt(att.fileName || '') || (String(att.mimeType || '').includes('pdf') ? '.pdf' : ''),
                mimeType: att.mimeType || '',
                url: dlUrl,
                mode: 'url',
                source: '指定卡片附件流',
              });
            }
            if (atts.length) break;
          } catch (e) {}
        }
      }
      if (!seenChild.has(cid)) {
        seenChild.add(cid);
        onProgress(`🎯 正在穿透指定卡片：${curPath} · 已发现 ${registry.items.length} 个`);
        try {
          const children = await fetchAllPages(`${primaryBase}/courses/${courseId}/contents/${cid}/children?limit=100`, diag);
          for (const ch of children) {
            if (ch && ch.id) await walk(ch.id, ch, curPath, depth + 1);
          }
        } catch (e) {}
      }
    }

    await walk(cardContentId, null, cardTitle, 0);
    return registry.items.length > 0;
  }

  // ===== STRICT Binary Magic-Byte Verification (ZERO Fake 97.6KB HTML Shells!) =====
  async function verifyBlobIsRealFile(blob, contentType, expectPdf) {
    const ct = String(contentType || '').toLowerCase();
    const headBuf = await blob.slice(0, 1024).arrayBuffer();
    const headBytes = new Uint8Array(headBuf);
    const headText = new TextDecoder('utf-8', { fatal: false }).decode(headBytes).trimStart();
    const headLower = headText.toLowerCase();

    // Check if HTML wrapper page
    if (
      ct.includes('text/html') ||
      headLower.startsWith('<!doctype html') ||
      headLower.startsWith('<html') ||
      headLower.startsWith('<head') ||
      headLower.includes('<title>blackboard')
    ) {
      // Try extracting an embedded real bbcswebdav / download URL from the HTML wrapper!
      const fullHtml = blob.size < 300000 ? await blob.text() : headText;
      const m = fullHtml.match(/(?:https?:\/\/[^"'\\s<>]+)?(\/bbcswebdav\/[^"'\\s<>]+|\/learn\/api\/[^"'\\s<>]+\/attachments\/[^"'\\s<>]+\/download)/i);
      return { ok: false, reason: 'HTML预览页而非真文件', extractedUrl: m ? toAbsUrl(m[0]) : null };
    }

    if (expectPdf) {
      if (!headText.includes('%PDF-')) {
        return { ok: false, reason: '文件头不含 %PDF- 标识', extractedUrl: null };
      }
    }

    if (blob.size < 256) {
      return { ok: false, reason: `文件过小 (${blob.size}B)`, extractedUrl: null };
    }

    return { ok: true };
  }

  async function triggerUiCardClick(menuBtn) {
    menuBtn.scrollIntoView({ behavior: 'instant', block: 'center' });
    menuBtn.click();
    await sleep(350);
    const menuCandidates = Array.from(
      document.querySelectorAll('[role="menuitem"], [role="option"], li button, li a, ul button, ul a, .menu-item')
    );
    const dlTarget = menuCandidates.find((el) => {
      if (!el.offsetParent) return false;
      const t = (el.innerText || el.textContent || el.getAttribute('aria-label') || '').trim();
      return /download original file|下载原始文件|下载原文件|^download$/i.test(t);
    });
    if (!dlTarget) {
      document.body.click();
      throw new Error('未在菜单中找到 "Download original file"');
    }
    dlTarget.click();
    await sleep(500);
  }

  async function downloadVerifiedItem(item, prefixFolder) {
    const expectPdf = isPdfLike(item);
    const urlsToTry = item.candidateUrls.filter((u) => u && !isSpaPreviewUrl(u));
    let lastErr = '';

    for (let idx = 0; idx < urlsToTry.length; idx++) {
      let url = urlsToTry[idx];
      try {
        const res = await fetch(url, { credentials: 'include', redirect: 'follow' });
        if (!res.ok) {
          lastErr = `HTTP ${res.status}`;
          continue;
        }
        const ct = res.headers.get('content-type') || '';
        let blob = await res.blob();
        let check = await verifyBlobIsRealFile(blob, ct, expectPdf);

        // If Blackboard returned an HTML redirector containing a real bbcswebdav URL, follow it once!
        if (!check.ok && check.extractedUrl && !urlsToTry.includes(check.extractedUrl)) {
          const res2 = await fetch(check.extractedUrl, { credentials: 'include', redirect: 'follow' });
          if (res2.ok) {
            blob = await res2.blob();
            check = await verifyBlobIsRealFile(blob, res2.headers.get('content-type') || '', expectPdf);
          }
        }

        if (!check.ok) {
          lastErr = check.reason;
          continue;
        }

        // Verified genuine binary file! Save cleanly.
        let finalName = item.fileName;
        if (prefixFolder && item.folder && !['根目录', '当前页面', '当前文档页'].includes(item.folder)) {
          const folderPrefix = sanitizeName(item.folder.split(' / ').slice(-2).join('_'));
          if (folderPrefix && !finalName.startsWith(folderPrefix)) {
            finalName = `${folderPrefix}__${finalName}`;
          }
        }

        const blobUrl = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = blobUrl;
        a.download = finalName;
        a.style.display = 'none';
        document.body.appendChild(a);
        a.click();
        setTimeout(() => {
          URL.revokeObjectURL(blobUrl);
          a.remove();
        }, 1500);

        const sizeStr = blob.size > 1024 * 1024
          ? (blob.size / (1024 * 1024)).toFixed(2) + ' MB'
          : Math.round(blob.size / 1024) + ' KB';
        return { ok: true, detail: `✓ 真文件 (${sizeStr})` };
      } catch (err) {
        lastErr = err.message;
      }
    }

    // Fallback to UI "..." -> "Download original file" click if this card is visible on screen!
    if (item.menuBtn) {
      await triggerUiCardClick(item.menuBtn);
      return { ok: true, detail: '✓ 已触发原文件下载' };
    }

    throw new Error(lastErr || '所有候选链接均返回网页壳而非真PDF');
  }

  async function autoExpandVisibleFolders(onStatus, scopeRoot) {
    const root = scopeRoot || document;
    let totalClicked = 0;
    for (let round = 0; round < 4; round++) {
      const toggles = Array.from(
        root.querySelectorAll('button[aria-expanded="false"], [role="button"][aria-expanded="false"]')
      ).filter((el) => {
        if (!el.offsetParent || el.closest('#' + PANEL_ID)) return false;
        const txt = (el.innerText || el.getAttribute('aria-label') || '').trim();
        return txt.length > 0 && !/more options|更多选项|menu|菜单/i.test(txt);
      });
      if (!toggles.length) break;
      for (const btn of toggles) {
        btn.click();
        totalClicked++;
        onStatus(`📂 正在自动展开文件夹 (${totalClicked})...`);
        await sleep(240);
      }
      await sleep(750);
    }
    return totalClicked;
  }

  // ===== Floating UI =====
  const panel = document.createElement('div');
  panel.id = PANEL_ID;
  Object.assign(panel.style, {
    position: 'fixed',
    right: '18px',
    bottom: '18px',
    width: '460px',
    maxWidth: 'calc(100vw - 24px)',
    maxHeight: '85vh',
    background: '#FFFFFF',
    color: '#0F172A',
    border: '1px solid #CBD5E1',
    borderRadius: '16px',
    boxShadow: '0 16px 42px rgba(15, 23, 42, 0.24)',
    zIndex: '2147483647',
    display: 'flex',
    flexDirection: 'column',
    fontFamily: '-apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif',
    fontSize: '13px',
    overflow: 'hidden',
  });

  panel.innerHTML = `
    <div style="background:linear-gradient(135deg,#4F46E5,#0EA5E9);color:#fff;padding:12px 15px;display:flex;align-items:center;justify-content:space-between;gap:10px;">
      <div>
        <div style="font-weight:800;font-size:14.5px;">📥 Blackboard PDF 批量下载助手 v3.2</div>
        <div style="font-size:11.5px;opacity:.92;">真 PDF 强校验 · 指定卡片精准下载 · 默认屏蔽冗余 WebDAV 直链</div>
      </div>
      <div style="display:flex;gap:6px;">
        <button id="fsbb-min" title="折叠/展开" style="border:none;background:rgba(255,255,255,.2);color:#fff;width:28px;height:28px;border-radius:8px;cursor:pointer;font-size:14px;">—</button>
        <button id="fsbb-close" title="关闭" style="border:none;background:rgba(255,255,255,.2);color:#fff;width:28px;height:28px;border-radius:8px;cursor:pointer;font-size:16px;">×</button>
      </div>
    </div>

    <div id="fsbb-body" style="display:flex;flex-direction:column;flex:1;min-height:0;">
      <div id="fsbb-course-bar" style="display:none;padding:9px 14px;background:#EEF2FF;border-bottom:1px solid #C7D2FE;gap:8px;align-items:center;">
        <select id="fsbb-course-select" style="flex:1;padding:6px 8px;border:1px solid #A5B4FC;border-radius:8px;font-size:12.5px;background:#fff;"></select>
        <button id="fsbb-scan-course" style="border:none;background:#4F46E5;color:#fff;padding:6px 11px;border-radius:8px;cursor:pointer;font-size:12px;font-weight:700;white-space:nowrap;">扫描此课</button>
      </div>

      <div style="padding:9px 14px;background:#F8FAFC;border-bottom:1px solid #E2E8F0;display:flex;flex-wrap:wrap;gap:8px;align-items:center;justify-content:space-between;">
        <div style="display:flex;gap:10px;align-items:center;flex-wrap:wrap;">
          <label style="display:flex;align-items:center;gap:4px;cursor:pointer;font-weight:600;">
            <input type="checkbox" id="fsbb-only-pdf" checked /> 仅看 PDF
          </label>
          <label style="display:flex;align-items:center;gap:4px;cursor:pointer;font-weight:600;" title="优先只展示官方附件流/卡片下载项，屏蔽重复或杂乱的 WebDAV 直链">
            <input type="checkbox" id="fsbb-hide-webdav" checked /> 屏蔽直链
          </label>
          <label style="display:flex;align-items:center;gap:4px;cursor:pointer;">
            <input type="checkbox" id="fsbb-prefix-folder" checked /> 加章节前缀
          </label>
        </div>
        <div style="display:flex;gap:6px;flex-wrap:wrap;">
          <button id="fsbb-pick-card" title="在页面上点选任意一个已展开的卡片，只扫描并下载该卡片下的 PDF" style="border:1px solid #6366F1;background:#EEF2FF;color:#4338CA;padding:4px 8px;border-radius:7px;cursor:pointer;font-size:12px;font-weight:700;">🎯 指定卡片</button>
          <button id="fsbb-expand" title="自动点开当前页（或指定卡片内）所有折叠文件夹" style="border:1px solid #CBD5E1;background:#fff;padding:4px 8px;border-radius:7px;cursor:pointer;font-size:12px;">📂 自动展开</button>
          <button id="fsbb-rescan" style="border:1px solid #CBD5E1;background:#fff;padding:4px 9px;border-radius:7px;cursor:pointer;font-size:12px;font-weight:600;">🔄 全课重扫</button>
        </div>
      </div>

      <div id="fsbb-target-banner" style="display:none;padding:7px 14px;background:#FEF3C7;border-bottom:1px solid #FDE68A;align-items:center;justify-content:space-between;gap:8px;font-size:12px;color:#92400E;">
        <span id="fsbb-target-label" style="font-weight:700;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;">🎯 当前限定卡片</span>
        <button id="fsbb-clear-target" style="border:1px solid #F59E0B;background:#fff;color:#92400E;padding:2px 8px;border-radius:6px;cursor:pointer;font-size:11.5px;font-weight:700;white-space:nowrap;">切回全课</button>
      </div>

      <div style="padding:8px 14px;border-bottom:1px solid #E2E8F0;display:flex;gap:6px;align-items:center;flex-wrap:wrap;">
        <select id="fsbb-folder-filter" style="max-width:165px;padding:6px 8px;border:1px solid #CBD5E1;border-radius:8px;font-size:12px;background:#fff;" title="按卡片/文件夹快速筛选">
          <option value="ALL">📁 全部卡片/目录</option>
        </select>
        <input id="fsbb-filter" type="text" placeholder="按文件名筛选（如 Sol / Day 1）..." style="flex:1;min-width:110px;padding:6px 9px;border:1px solid #CBD5E1;border-radius:8px;font-size:12.5px;outline:none;" />
        <button id="fsbb-sel-all" style="border:1px solid #CBD5E1;background:#F8FAFC;padding:5px 8px;border-radius:7px;cursor:pointer;font-size:12px;">全选</button>
        <button id="fsbb-sel-none" style="border:1px solid #CBD5E1;background:#F8FAFC;padding:5px 8px;border-radius:7px;cursor:pointer;font-size:12px;">清空</button>
      </div>

      <div id="fsbb-status" style="padding:8px 14px;font-size:12px;color:#334155;background:#EEF2FF;border-bottom:1px solid #E2E8F0;">准备扫描...</div>

      <div id="fsbb-list" style="flex:1;overflow-y:auto;padding:8px 14px;min-height:140px;max-height:310px;display:flex;flex-direction:column;gap:6px;"></div>

      <details style="padding:6px 14px;background:#F8FAFC;border-top:1px solid #E2E8F0;font-size:11.5px;color:#64748B;">
        <summary style="cursor:pointer;user-select:none;">🔍 查看扫描诊断日志（排查接口/失败原因）</summary>
        <pre id="fsbb-diag" style="margin:6px 0 2px;max-height:100px;overflow:auto;white-space:pre-wrap;font-size:11px;background:#fff;padding:6px;border-radius:6px;border:1px solid #E2E8F0;"></pre>
      </details>

      <div style="padding:10px 14px;background:#F8FAFC;border-top:1px solid #E2E8F0;display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap;">
        <span id="fsbb-count" style="font-size:12px;color:#475569;font-weight:700;">已选 0 个</span>
        <div style="display:flex;gap:8px;">
          <button id="fsbb-copy-links" style="border:1px solid #CBD5E1;background:#fff;padding:7px 10px;border-radius:9px;cursor:pointer;font-size:12px;font-weight:600;">📋 复制直链</button>
          <button id="fsbb-download" style="border:none;background:#4F46E5;color:#fff;padding:7px 14px;border-radius:9px;cursor:pointer;font-size:12.5px;font-weight:700;">⬇️ 校验并下载选中</button>
        </div>
      </div>
    </div>
  `;

  document.body.appendChild(panel);

  let allFiles = [];
  const selectedIds = new Set();
  let isDownloading = false;
  let manualCourseId = null;
  let pickedCardEl = null;
  let pickedCardTitle = '';
  let isPickingCard = false;

  const $ = (id) => panel.querySelector('#' + id);

  function hasNonWebdavItems() {
    return allFiles.some((f) => f.channel === 'attachment' || f.channel === 'ui_click');
  }

  function refreshFolderDropdown() {
    const sel = $('fsbb-folder-filter');
    const prev = sel.value || 'ALL';
    const hideWebdav = $('fsbb-hide-webdav').checked && (Boolean(pickedCardEl) || hasNonWebdavItems());
    const baseList = hideWebdav ? allFiles.filter((f) => f.channel !== 'webdav') : allFiles;
    const folders = Array.from(new Set(baseList.map((f) => f.folder).filter(Boolean))).sort();
    sel.innerHTML = `<option value="ALL">📁 全部卡片/目录 (${folders.length})</option>` +
      folders.map((fo) => `<option value="${fo.replace(/"/g, '&quot;')}">${fo}</option>`).join('');
    if (folders.includes(prev)) sel.value = prev;
    else sel.value = 'ALL';
  }

  function getVisibleFiles() {
    const onlyPdf = $('fsbb-only-pdf').checked;
    // When "屏蔽直链" is checked, hide pure WebDAV links (always in 指定卡片 mode, or whenever official attachment/card items exist)
    const hideWebdav = $('fsbb-hide-webdav').checked && (Boolean(pickedCardEl) || hasNonWebdavItems());
    const folderVal = $('fsbb-folder-filter').value || 'ALL';
    const kw = ($('fsbb-filter').value || '').trim().toLowerCase();
    return allFiles.filter((f) => {
      if (onlyPdf && !isPdfLike(f)) return false;
      if (hideWebdav && f.channel === 'webdav') return false;
      if (folderVal !== 'ALL' && f.folder !== folderVal) return false;
      if (kw && !(f.fileName + ' ' + f.folder).toLowerCase().includes(kw)) return false;
      return true;
    });
  }

  function renderList() {
    const visible = getVisibleFiles();
    const listEl = $('fsbb-list');
    if (!visible.length) {
      listEl.innerHTML = `<div style="text-align:center;color:#64748B;padding:22px 8px;">未发现匹配文件。<br/><span style="font-size:11.5px;">可点上方「📂 自动展开」再「🔄 重新扫描」，或取消勾选「仅看 PDF」。</span></div>`;
    } else {
      listEl.innerHTML = visible.map((f) => {
        const checked = selectedIds.has(f.id) ? 'checked' : '';
        const badge = f.mode === 'ui_click'
          ? '<span style="background:#FEF3C7;color:#B45309;padding:1px 6px;border-radius:99px;font-size:10.5px;font-weight:700;">原文件按钮</span>'
          : `<span style="background:#E0F2FE;color:#0369A1;padding:1px 6px;border-radius:99px;font-size:10.5px;font-weight:700;">${f.source}</span>`;
        const stHtml = f.statusText
          ? `<div style="font-size:11.5px;font-weight:700;margin-top:3px;color:${f.statusText.startsWith('✓') ? '#059669' : '#DC2626'};">${f.statusText}</div>`
          : '';
        return `
          <label style="display:flex;align-items:flex-start;gap:8px;padding:7px 9px;border:1px solid #E2E8F0;border-radius:9px;background:#fff;cursor:pointer;">
            <input type="checkbox" data-fid="${f.id}" ${checked} style="margin-top:3px;accent-color:#4F46E5;" />
            <div style="min-width:0;flex:1;">
              <div style="font-weight:700;color:#0F172A;word-break:break-all;">${f.fileName} ${badge}</div>
              <div style="font-size:11.5px;color:#64748B;margin-top:2px;">📁 ${f.folder}${f.candidateUrls.length > 1 ? ` · ${f.candidateUrls.length}条候选流` : ''}</div>
              ${stHtml}
            </div>
          </label>`;
      }).join('');

      listEl.querySelectorAll('input[data-fid]').forEach((cb) => {
        cb.onchange = () => {
          const id = cb.getAttribute('data-fid');
          if (cb.checked) selectedIds.add(id);
          else selectedIds.delete(id);
          updateCount();
        };
      });
    }
    updateCount();
  }

  function updateCount() {
    const visible = getVisibleFiles();
    const selCount = visible.filter((f) => selectedIds.has(f.id)).length;
    $('fsbb-count').textContent = `已选 ${selCount} / ${visible.length} 个`;
  }

  async function runScan(overrideCourseId) {
    const statusEl = $('fsbb-status');
    const diag = [];
    const registry = new FileRegistry();
    allFiles = [];
    selectedIds.clear();
    renderList();

    const detected = detectIdsFromUrl();
    const courseId = overrideCourseId || manualCourseId || detected.courseId;
    const focusContentId = detected.contentId;
    diag.push(`URL: ${window.location.pathname} | courseId=${courseId || 'none'} | contentId=${focusContentId || 'none'}`);

    if (!courseId) {
      statusEl.textContent = '当前在课程总列表页，正在读取你的全部课程列表...';
      const courses = await discoverCourses(diag);
      if (courses.length) {
        const bar = $('fsbb-course-bar');
        const sel = $('fsbb-course-select');
        bar.style.display = 'flex';
        sel.innerHTML = courses.map((c) => `<option value="${c.id}">${c.name} (${c.id})</option>`).join('');
        statusEl.textContent = `✅ 已识别到 ${courses.length} 门课程！在上方下拉框选课后点「扫描此课」。`;
      }
    }

    if (courseId) {
      statusEl.textContent = `正在深度穿透扫描课程 (${courseId}) 的所有目录、Lectures 文档页与附件流...`;
      await scanCourseViaApi(courseId, focusContentId, registry, (msg) => {
        statusEl.textContent = msg;
      }, diag);
    }

    // Supplement with live DOM real links & Ultra "..." file cards
    scanViaDom(registry);
    allFiles = registry.items;
    diag.push(`Total verified candidates: ${allFiles.length}`);
    $('fsbb-diag').textContent = diag.join('\n');

    allFiles.forEach((f) => {
      if (isPdfLike(f)) selectedIds.add(f.id);
    });
    refreshFolderDropdown();

    const visiblePdfCount = getVisibleFiles().filter(isPdfLike).length;
    const hiddenWebdavCount = allFiles.filter((f) => f.channel === 'webdav').length;
    if (allFiles.length) {
      const hideNote = ($('fsbb-hide-webdav').checked && hasNonWebdavItems() && hiddenWebdavCount > 0)
        ? `（已屏蔽 ${hiddenWebdavCount} 条冗余直链）`
        : '';
      statusEl.textContent = `✅ 扫描完成！当前展示 ${visiblePdfCount} 个 PDF${hideNote}。`;
    } else if (courseId) {
      statusEl.textContent = '⚠️ 暂未扫到直连附件流。可点上方「🎯 指定卡片」点选已展开的卡片，或点「📂 自动展开」再重扫。';
    }
    renderList();
  }

  // ===== Targeted Expanded Card Scanner & Visual Picker =====
  async function scanPickedCard(cardEl) {
    const statusEl = $('fsbb-status');
    const diag = [];
    const registry = new FileRegistry();
    allFiles = [];
    selectedIds.clear();
    pickedCardEl = cardEl;
    pickedCardTitle = guessCardTitle(cardEl);

    $('fsbb-target-banner').style.display = 'flex';
    $('fsbb-target-label').textContent = `🎯 已锁定指定卡片：${pickedCardTitle}`;

    const detected = detectIdsFromUrl();
    const courseId = manualCourseId || detected.courseId;
    const cardContentId = extractContentIdFromElement(cardEl);
    diag.push(`PICKED_CARD title="${pickedCardTitle}" | courseId=${courseId || 'none'} | cardContentId=${cardContentId || 'none'}`);

    // 1) If we detected a Blackboard contentId on this card, traverse ONLY this card via API (catches sub-folders inside it!)
    if (courseId && cardContentId) {
      statusEl.textContent = `🎯 正在通过接口深度扫描指定卡片「${pickedCardTitle}」...`;
      await scanTargetCardViaApi(courseId, cardContentId, pickedCardTitle, registry, (msg) => {
        statusEl.textContent = msg;
      }, diag);
    }

    // 2) Scan DOM strictly inside the selected expanded card subtree (catches all visible files & "..." Download original file cards!)
    scanViaDom(registry, cardEl, pickedCardTitle);

    allFiles = registry.items;
    diag.push(`Picked card total files: ${allFiles.length}`);
    $('fsbb-diag').textContent = diag.join('\n');

    allFiles.forEach((f) => {
      if (isPdfLike(f)) selectedIds.add(f.id);
    });
    refreshFolderDropdown();

    const visibleNow = getVisibleFiles();
    const hiddenWebdav = allFiles.filter((f) => f.channel === 'webdav').length;
    const hideNote = ($('fsbb-hide-webdav').checked && hiddenWebdav > 0) ? `（已自动屏蔽 ${hiddenWebdav} 条直链）` : '';
    statusEl.textContent = visibleNow.length
      ? `🎯 指定卡片「${pickedCardTitle}」扫描完成！共 ${visibleNow.length} 个文件${hideNote}。`
      : (hiddenWebdav > 0
          ? `⚠️ 卡片「${pickedCardTitle}」内仅有 ${hiddenWebdav} 条 WebDAV 直链，取消勾选上方「屏蔽直链」即可显示。`
          : `⚠️ 在卡片「${pickedCardTitle}」内暂未发现文件。请先展开该卡片（或点「📂 自动展开」），或点更外一层容器再试。`);
    renderList();
  }

  function startCardPickerMode() {
    if (isPickingCard) return;
    isPickingCard = true;
    const statusEl = $('fsbb-status');
    statusEl.textContent = '🎯 选卡模式已开启：移动鼠标高亮任意已展开的课程卡片/文件夹并点击（按 Esc 取消）...';

    let lastHl = null;
    let lastOutline = '';

    function findBestCardContainer(target) {
      if (!target || target.closest('#' + PANEL_ID)) return null;
      // Prefer Blackboard Ultra module / folder / learning-module / content-item containers
      const semantic = target.closest(
        '[data-content-id], [class*="content-item"], [class*="learning-module"], [class*="folder"], [class*="outline-item"], article, section, li'
      );
      return semantic || target;
    }

    function clearHl() {
      if (lastHl) {
        lastHl.style.outline = lastOutline;
        lastHl = null;
      }
    }

    function onMove(e) {
      const box = findBestCardContainer(e.target);
      if (box === lastHl) return;
      clearHl();
      if (box) {
        lastHl = box;
        lastOutline = box.style.outline || '';
        box.style.outline = '3px dashed #4F46E5';
      }
    }

    function cleanup() {
      isPickingCard = false;
      clearHl();
      document.removeEventListener('mousemove', onMove, true);
      document.removeEventListener('click', onClick, true);
      document.removeEventListener('keydown', onKey, true);
      document.body.style.cursor = '';
    }

    function onClick(e) {
      if (e.target.closest('#' + PANEL_ID)) return;
      e.preventDefault();
      e.stopPropagation();
      const box = findBestCardContainer(e.target);
      cleanup();
      if (box) scanPickedCard(box);
    }

    function onKey(e) {
      if (e.key === 'Escape') {
        cleanup();
        statusEl.textContent = '已退出指定卡片选择模式。';
      }
    }

    document.body.style.cursor = 'crosshair';
    document.addEventListener('mousemove', onMove, true);
    document.addEventListener('click', onClick, true);
    document.addEventListener('keydown', onKey, true);
  }

  $('fsbb-close').onclick = () => panel.remove();
  $('fsbb-min').onclick = () => {
    const body = $('fsbb-body');
    body.style.display = body.style.display === 'none' ? 'flex' : 'none';
  };
  $('fsbb-only-pdf').onchange = renderList;
  $('fsbb-hide-webdav').onchange = () => { refreshFolderDropdown(); renderList(); };
  $('fsbb-folder-filter').onchange = renderList;
  $('fsbb-filter').oninput = renderList;
  $('fsbb-pick-card').onclick = () => { if (!isDownloading) startCardPickerMode(); };
  $('fsbb-clear-target').onclick = () => {
    pickedCardEl = null;
    pickedCardTitle = '';
    $('fsbb-target-banner').style.display = 'none';
    if (!isDownloading) runScan();
  };
  $('fsbb-rescan').onclick = () => {
    if (isDownloading) return;
    pickedCardEl = null;
    pickedCardTitle = '';
    $('fsbb-target-banner').style.display = 'none';
    runScan();
  };
  $('fsbb-scan-course').onclick = () => {
    manualCourseId = $('fsbb-course-select').value;
    pickedCardEl = null;
    $('fsbb-target-banner').style.display = 'none';
    if (manualCourseId && !isDownloading) runScan(manualCourseId);
  };
  $('fsbb-expand').onclick = async () => {
    if (isDownloading) return;
    const scope = pickedCardEl || document;
    const n = await autoExpandVisibleFolders((msg) => { $('fsbb-status').textContent = msg; }, scope);
    $('fsbb-status').textContent = `📂 已自动展开 ${n} 个折叠项，正在重新扫描...`;
    await sleep(500);
    if (pickedCardEl) scanPickedCard(pickedCardEl);
    else runScan();
  };
  $('fsbb-sel-all').onclick = () => { getVisibleFiles().forEach((f) => selectedIds.add(f.id)); renderList(); };
  $('fsbb-sel-none').onclick = () => { getVisibleFiles().forEach((f) => selectedIds.delete(f.id)); renderList(); };

  $('fsbb-copy-links').onclick = async () => {
    const targets = getVisibleFiles().filter((f) => selectedIds.has(f.id) && f.url);
    if (!targets.length) return alert('当前选中项无直链，请直接点「⬇️ 校验并下载选中」。');
    const txt = targets.map((t) => `${t.fileName}\t${t.url}`).join('\n');
    try {
      await navigator.clipboard.writeText(txt);
      $('fsbb-status').textContent = `📋 已复制 ${targets.length} 条直链到剪贴板。`;
    } catch (e) {
      prompt('复制以下链接：', txt);
    }
  };

  $('fsbb-download').onclick = async () => {
    if (isDownloading) return;
    const targets = getVisibleFiles().filter((f) => selectedIds.has(f.id));
    if (!targets.length) return alert('请先勾选至少一个文件。');
    const prefixFolder = $('fsbb-prefix-folder').checked;
    isDownloading = true;
    const btn = $('fsbb-download');
    const statusEl = $('fsbb-status');
    btn.disabled = true;
    btn.style.opacity = '0.6';

    let okCount = 0;
    let failCount = 0;

    for (let i = 0; i < targets.length; i++) {
      const item = targets[i];
      statusEl.textContent = `⬇️ 正在校验并下载 (${i + 1}/${targets.length})：${item.fileName} ...`;
      try {
        const res = await downloadVerifiedItem(item, prefixFolder);
        item.statusText = res.detail;
        okCount++;
      } catch (err) {
        item.statusText = `✗ 已拦截未保存：${err.message}`;
        failCount++;
      }
      renderList();
      if (i < targets.length - 1) await sleep(750);
    }

    isDownloading = false;
    btn.disabled = false;
    btn.style.opacity = '1';

    statusEl.textContent = failCount === 0
      ? `🎉 全部校验通过！共下载 ${okCount} 个真实有效文件（0 个损坏 HTML 壳）。`
      : `⚠️ 完成：成功 ${okCount} 个真文件，拦截 ${failCount} 个无效链接（未写入假文件，可在列表中查看原因）。`;
  };

  runScan();
})();
