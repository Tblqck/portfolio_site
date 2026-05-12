'use strict';

(function () {
    const el = document.getElementById('typewriter');
    if (!el) return;

    const words   = ['think.', 'automate.', 'predict.', 'scale.'];
    const SPEED_TYPE   = 90;
    const SPEED_DELETE = 50;
    const PAUSE_AFTER  = 2000;
    const PAUSE_EMPTY  = 400;

    let wordIdx  = 0;
    let charIdx  = 0;
    let deleting = false;

    function tick() {
        const word    = words[wordIdx];
        const current = el.textContent;

        if (!deleting) {
            // typing
            el.textContent = word.slice(0, charIdx + 1);
            charIdx++;

            if (charIdx === word.length) {
                deleting = true;
                setTimeout(tick, PAUSE_AFTER);
                return;
            }
            setTimeout(tick, SPEED_TYPE);
        } else {
            // deleting
            el.textContent = word.slice(0, charIdx - 1);
            charIdx--;

            if (charIdx === 0) {
                deleting = false;
                wordIdx  = (wordIdx + 1) % words.length;
                setTimeout(tick, PAUSE_EMPTY);
                return;
            }
            setTimeout(tick, SPEED_DELETE);
        }
    }

    // Start after entrance animation settles
    setTimeout(tick, 1200);
})();
