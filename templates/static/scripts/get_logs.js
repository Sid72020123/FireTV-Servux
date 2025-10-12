'use strict';

const logs_update_interval = 1000;
const logs_display = document.getElementById("log-display-area");

function autoScroll() {
    logs_display.scrollTop = logs_display.scrollHeight;
    /*
    const wasAtBottom = logs_display.scrollTop + logs_display.clientHeight >= logs_display.scrollHeight - 5;
    if (wasAtBottom) {
        requestAnimationFrame(() => {
        logs_display.scrollTop = logs_display.scrollHeight;
        });
    }
    */
}

function get_logs(){
    progress_display.innerHTML = `<i class="color-cyan">Current Action:</i> <i>Getting / Updating logs ...</i>`;

    fetch(`/api/get_logs/ip_finder`)
    .then(response => {
        if (!response.ok) {
            progress_display.innerHTML = `<i class="color-red">Current Action: Logs fetching failed!</i>`;
            // progress_display.style.display = "block";
            throw new Error(`HTTP ${response.status}`);
        }
        return response.json();
    })
    .then(d => {
        progress_display.innerHTML = `<i class="color-cyan">Current Action:</i> <i>[none]</i>`
        // progress_display.style.display = "none";
        logs_display.innerHTML = d.logs;
        autoScroll();
        return d;
    }
    )
    .catch(err => {
        progress_display.innerHTML = `<i class="color-red">Current Action: Logs fetching failed!</i>`;
        // progress_display.style.display = "block";
        console.error('Fetch error:', err)}
    );
};

logs_display.scrollTop = logs_display.scrollHeight;
setInterval(get_logs, logs_update_interval);