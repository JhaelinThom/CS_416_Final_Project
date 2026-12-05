$("#toggle").on("click", toggleMode);

function setTheme(mode) {
    document.documentElement.setAttribute('data-bs-theme', mode);
}
function toggleMode() {
    console.log("toggle clicked...");
    const currentMode = document.documentElement.getAttribute('data-bs-theme');
        setTheme(currentMode === 'dark' ? 'light' : 'dark');
}

