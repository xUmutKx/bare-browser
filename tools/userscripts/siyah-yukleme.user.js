// ==UserScript==
// @name         Bare Siyah Yükleme
// @namespace    bare-siyah-yukleme
// @version      0.1
// @description  Koyu temada sayfa yüklenirken beyaz yerine siyah katman
// @match        *://*/*
// @run-at       document-start
// @noframes
// @grant        none
// ==/UserScript==
(() => {
  'use strict';
  if (!matchMedia('(prefers-color-scheme: dark)').matches) return;
  const cover = document.createElement('div');
  cover.id = 'bare-siyah';
  cover.style.cssText = 'position:fixed;inset:0;background:#000;z-index:2147483647;pointer-events:none';
  const put = () => document.documentElement && document.documentElement.append(cover);
  if (!put()) new MutationObserver((_, o) => { if (document.documentElement) { o.disconnect(); put(); } })
    .observe(document, { childList: true });
  // Lift it once the page is parsed and has had a moment to take its dark style; never keep it long.
  const lift = () => cover.remove();
  addEventListener('DOMContentLoaded', () => setTimeout(lift, 300), { once: true });
  setTimeout(lift, 2500);
})();
