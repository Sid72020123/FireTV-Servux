'use strict';

const status_update_interval = 10000;
const device_name_update_interval = 180000;
const progress_display = document.getElementById("progress");
const device_name_display = document.getElementById("dn");
const server_status_display = document.getElementById("s-status");
const firetv_connection_status_display = document.getElementById("s-ftv-status");
const server_status_time_display = document.getElementById("s-status-time");
const firetv_connection_status_time_display = document.getElementById("s-ftv-status-time");

function send_firetv_remote_request(type, data){
    progress_display.innerHTML = `<i class="color-cyan">Current Action:</i> <i>Sending '${type}/${data}' ...</i>`;
    // progress_display.style.display = "block";
    if (type == "system") {
        if (data == "find_ip") {
              window.open('/logs', '_blank', 'noopener,noreferrer');
        }
    }
    fetch(`/api/${type}/${data}`)
    .then(response => {
        if (!response.ok) {
            progress_display.innerHTML = `<i class="color-red">Current Action: Request '${type}/${data}' failed!</i>`;
            // progress_display.style.display = "block";
            throw new Error(`HTTP ${response.status}`);
        }
        return response.json();
    })
    .then(d => {
        progress_display.innerHTML = `<i class="color-cyan">Current Action:</i> <i>[none]</i>`
        // progress_display.style.display = "none";
        if (type == "system") {
            if (data == "screenshot") {
                window.open('static/screenshots/screenshot.png', '_blank', 'noopener,noreferrer');
            }
        }
        return d;
    }
    )
    .catch(err => {
        progress_display.innerHTML = `<i class="color-red">Current Action: Request '${type}/${data}' failed!</i>`;
        // progress_display.style.display = "block";
        console.error('Fetch error:', err)}
    );
};

function remote_nav(type) {
    console.log(`NAV --> ${type}`)
    send_firetv_remote_request("nav", type);
}

function remote_system(type) {
    console.log(`SYSTEM --> ${type}`)
    send_firetv_remote_request("system", type);
}

function remote_media(type) {
    console.log(`MEDIA --> ${type}`)
    send_firetv_remote_request("media", type);
}

function remote_input_text() {
    const text = prompt("Enter text:");

    if (text === null || text.trim() === ""){
        return;
    }

    progress_display.innerHTML = `<i class="color-cyan">Current Action:</i> <i>Sending text '${text}' ...</i>`;

    fetch(`/api/input_text?text=${encodeURIComponent(text)}`)
    .then(response => {
        if (!response.ok) {
            progress_display.innerHTML = `<i class="color-red">Current Action: Request '${type}/${data}' failed!</i>`;
            // progress_display.style.display = "block";
            throw new Error(`HTTP ${response.status}`);
        }
        return response.json();
    })
    .then(d => {
        progress_display.innerHTML = `<i class="color-cyan">Current Action:</i> <i>[none]</i>`
        // progress_display.style.display = "none";
        return d;
    }
    )
    .catch(err => {
        progress_display.innerHTML = `<i class="color-red">Current Action: Request '${type}/${data}' failed!</i>`;
        // progress_display.style.display = "block";
        console.error('Fetch error:', err)}
    );
}

function remote_launch_app(type) {
    console.log(`APPS --> ${type}`)
    send_firetv_remote_request("apps", type);
}

function update_api_connection_status() {
    // server_status_display.innerHTML = `<i>Loading...</i>`;

    fetch(`/api/`)
    .then(response => {
        if (!response.ok) {
            server_status_display.innerHTML = `<i class="color-red"><i class="fi fi-rr-cross-circle"></i> Disconnected!</i>`;
            server_status_time_display.textContent = "";
        }
        return response.json();
    })
    .then(d => {
        server_status_display.innerHTML = `<i class="color-green"><i class="fi fi-rr-check-circle"></i> Connected!</i>`;
        let ut = d["server_time"];
        server_status_time_display.textContent = `${ut}`;
        return d;
    }
    )
    .catch(err => {
            server_status_display.innerHTML = `<i class="color-red"><i class="fi fi-rr-cross-circle"></i> Disconnected!</i>`;
            server_status_time_display.textContent = "";
            console.log("API Connection Error", err);
        }
    );
}

function update_firetv_connection_status(dn=false) {
    // firetv_connection_status_display.innerHTML = `<i>Loading...</i>`;

    fetch(`/api/device_connection_status`)
    .then(response => {
        if (!response.ok) {
            firetv_connection_status_display.innerHTML = `<i class="color-red"><i class="fi fi-rr-cross-circle"></i> Disconnected!</i>`;
            device_name_display.classList.remove("color-green");
            device_name_display.classList.add("color-red");
            firetv_connection_status_time_display.textContent = "";
        }
        return response.json();
    })
    .then(d => {
        firetv_connection_status_display.innerHTML = d?.is_connected ? `<i class="color-green"><i class="fi fi-rr-check-circle"></i> Connected!</i>`: `<i class="color-red"><i class="fi fi-rr-cross-circle"></i> Disconnected!</i>`;
        if (d?.is_connected) {
            device_name_display.classList.remove("color-red");
            device_name_display.classList.add("color-green");
        } else {
            device_name_display.classList.remove("color-green");
            device_name_display.classList.add("color-red");
        }
        firetv_connection_status_time_display.textContent = `${d.last_updated}`;
        return d;
    }
    )
    .catch(err => {
            firetv_connection_status_display.innerHTML = `<i class="color-red"><i class="fi fi-rr-cross-circle"></i> Disconnected!</i>`;
            device_name_display.classList.remove("color-green");
            device_name_display.classList.add("color-red");
            firetv_connection_status_time_display.textContent = "";
            console.log("FireTV Connection Error", err);
        }
    );

    if (dn) {
        fetch(`/api/device_info`)
        .then(response => {
            if (!response.ok) {
                device_name_display.textContent = "<unknown>";
            }
            return response.json();
        })
        .then(d => {
            device_name_display.textContent = d.device_name_display;
        })
        .catch (err => {
            console.log("FireTV Connection Error", err);
            device_name_display.textContent = "<unknown>";
        })
    };
}

update_api_connection_status();
update_firetv_connection_status(true);
setInterval(update_api_connection_status, status_update_interval);
setInterval(update_firetv_connection_status, status_update_interval);
setInterval(update_firetv_connection_status, device_name_update_interval, true);

setInterval(() => location.reload(), 3600000); // Reload every hour in case of updates...