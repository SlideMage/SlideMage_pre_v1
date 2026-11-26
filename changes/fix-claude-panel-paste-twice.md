kind: fixed
reason: direct request: pasting with Ctrl+V in the Claude panel inserted the text twice

The terminal page's key handler (assets/terminal/terminal.js) answered Ctrl+V by asking Python to paste through the
bridge and returned false, which only keeps xterm from reading the key: the browser still ran its own paste into
xterm's hidden textarea, and xterm's listener for that paste event inserted the clipboard a second time. The handler now
calls preventDefault() for paste and copy, and a capture-phase listener drops any paste event of the browser before xterm
sees it, so every paste comes through bridge.paste_requested once (text, or an image). Test in test_terminal_page.py (the
page cannot run in the tests, so it checks the script's source).

NEW: Pasting with Ctrl+V into the Claude panel inserts the text once.
- Ctrl+Shift+V and Shift+Insert paste once as well.
