///old testing saving for notes sake will remove later
// // const { createElement } = require("react");

// // elementsList = document.getElementsByTagName("audio");
// // document.body.insertBefore(newDiv, currentDiv);

// // console.log(elementsList);

// // title = document.getElementById("home-title");

// // link =
// //   "https://cdnt-preview.dzcdn.net/api/1/1/3/0/6/0/306ebd961532fcb40f683c41402e4271.mp3?hdnea=exp=1797641333~acl=/api/1/1/3/0/6/0/306ebd961532fcb40f683c41402e4271.mp3*~data=user_id=0,application_id=42~hmac=f4c4df657585740b6a5c78089a8886467c659b3844f90bda7d424dff92386eb0";
// aud = new Audio(trackLink);

// // document.body.insertBefore(aud, title);

// // function func() {}
// // aud.addEventListener("canplaythrough", (func) => {
// //   aud.remove();
// //   // aud.play().catch(console.log);
// // });

// // console.log(tracksList[3]);

// DEAN REMOVE THE ABOVE COMMENTS BUT DON'T GET RID OF WHAT'S IN THE BOTTOM

document.addEventListener("DOMContentLoaded", () => {
    const songCard = document.getElementById("jamend_song_card");
    const muteBtn = document.getElementById("mute-btn");

    if (!songCard || !muteBtn) return;

    // SVG Icons
    const soundOnIcon = `
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"></polygon>
            <path d="M15.54 8.46a5 5 0 0 1 0 7.07"></path>
            <path d="M19.07 4.93a10 10 0 0 1 0 14.14"></path>
        </svg>`;

    const mutedIcon = `
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"></polygon>
            <line x1="23" y1="9" x2="17" y2="15"></line>
            <line x1="17" y1="9" x2="23" y2="15"></line>
        </svg>`;

    const audio = new Audio(jamendoTrackLink);
    audio.loop = true;

    // Helper to keep icon and accessibility label in sync
    function updateIcon() {
        const isSilent = audio.paused || audio.muted;
        muteBtn.innerHTML = isSilent ? mutedIcon : soundOnIcon;
        muteBtn.setAttribute("aria-label", isSilent ? "Unmute" : "Mute");
    }

    // Attempt autoplay on startup
    audio.play()
        .then(updateIcon)
        .catch(() => {
            // Show muted icon if browser blocks initial autoplay
            updateIcon();
            document.body.addEventListener("click", () => {
                if (audio.paused) {
                    audio.play().then(updateIcon);
                }
            }, { once: true });
        });

    // Toggle mute/play on button click
    muteBtn.addEventListener("click", (event) => {
        event.stopPropagation();

        if (audio.paused) {
            audio.play();
        } else {
            audio.muted = !audio.muted;
        }
        updateIcon();
    });
});
