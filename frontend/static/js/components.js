function loadComponent(element, path) {
    fetch(path)
        .then((res) => {
            if (!res.ok) throw new Error(`Failed to load component from the path: ${path}`);
            return res.text();
        })
        .then((data) => {
            element.innerHTML = data;
        })
        .catch((err) => {
            console.error(err);
            element.innerHTML = `
                <div class="component-error">
                    Failed to load component: "${path}"
                </div>`;
        });
}

class SiteHeader extends HTMLElement {
    connectedCallback() {
        loadComponent(this, "/components/header.html");
    }
}

class SiteFooter extends HTMLElement {
    connectedCallback() {
        loadComponent(this, "/components/footer.html");
    }
}

customElements.define("site-header", SiteHeader);
customElements.define("site-footer", SiteFooter);
