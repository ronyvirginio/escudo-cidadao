document.addEventListener("DOMContentLoaded", function() {
    if (!localStorage.getItem("cookies_aceitos")) {
        document.getElementById("cookieConsent").classList.remove("d-none");
    }
});

function aceitarCookies() {
    localStorage.setItem("cookies_aceitos", "true");
    document.getElementById("cookieConsent").classList.add("d-none");
}
