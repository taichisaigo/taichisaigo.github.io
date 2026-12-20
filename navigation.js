document.addEventListener("DOMContentLoaded", function () {

  const currentPage =
    window.location.pathname.split("/").pop() || "index.html";

  const isJapanese =
    currentPage === "ja.html" ||
    currentPage.endsWith("-ja.html");

  // 日英の対応ページ
  const pages = [
    {
      en: "index.html",
      ja: "ja.html",
      enText: "Home",
      jaText: "ホーム"
    },
    {
      en: "cv.html",
      ja: "cv-ja.html",
      enText: "CV",
      jaText: "CV"
    },
    {
      en: "works.html",
      ja: "works-ja.html",
      enText: "Works",
      jaText: "研究業績"
    }
  ];

  // URLからファイル名を取得
  function getFileName(url) {
    return new URL(url, window.location.href)
      .pathname.split("/").pop() || "index.html";
  }

  const navLinks = [
    ...document.querySelectorAll("#quarto-header a.nav-link")
  ];

  // 言語切り替えボタン
  const languageSwitch = navLinks.find(link =>
    link.textContent.trim() === "日本語"
  );

  // 現在の言語に合わせてナビゲーションを変更
  pages.forEach(page => {

    const link = navLinks.find(link =>
      link !== languageSwitch &&
      getFileName(link.href) === page.en
    );

    if (!link) return;

    const target = isJapanese ? page.ja : page.en;

    link.setAttribute("href", target);

    const label = link.querySelector(".menu-text") || link;
    label.textContent = isJapanese ? page.jaText : page.enText;

    const active = target === currentPage;

    link.classList.toggle("active", active);

    if (active) {
      link.setAttribute("aria-current", "page");
    } else {
      link.removeAttribute("aria-current");
    }

  });

  // 左上のサイト名も現在の言語のHomeへ
  const brand = document.querySelector(
    "#quarto-header a.navbar-brand"
  );

  if (brand) {
    brand.setAttribute(
      "href",
      isJapanese ? "ja.html" : "index.html"
    );
  }

  // 言語切り替えボタン
  if (languageSwitch) {

    const counterpart = {
      "index.html": "ja.html",
      "ja.html": "index.html",
      "cv.html": "cv-ja.html",
      "cv-ja.html": "cv.html",
      "works.html": "works-ja.html",
      "works-ja.html": "works.html"
    };

    languageSwitch.setAttribute(
      "href",
      counterpart[currentPage] ||
        (isJapanese ? "index.html" : "ja.html")
    );

    const label =
      languageSwitch.querySelector(".menu-text") || languageSwitch;

    label.textContent = isJapanese ? "English" : "日本語";
  }

});
