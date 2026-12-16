# Paste content format

Paste `body` values are **HTML**, in requests you send and in responses.

## Plain text

If the body you send contains no HTML tags, it is converted to HTML:

- each line becomes a paragraph (`<p>…</p>`), and empty lines become `<p><br></p>`;
- `&`, `<`, `>` and quotes are escaped;
- bare URLs (`https://…` or `www.…`) become links;
- `[label](https://example.com)` becomes a link with that label;
- `**bold**` and `*italic*` become `<strong>` and `<em>`.

For example, `Hello from the PasterLink API` comes back as
`<p>Hello from the PasterLink API</p>`.

## HTML

If the body contains HTML tags, it is kept as HTML and **sanitized**. Formatting
such as paragraphs, line breaks, headings (`h1`–`h3`), bold, italic, underline,
strikethrough, lists, block quotes, code blocks and links is kept. Anything else,
including scripts, images, iframes, forms and event attributes, is removed.

Note that text such as `a < b` can be read as the start of an HTML tag. If you
send plain text that contains `<` followed by a letter, escape it as `&lt;` or
send it as HTML.

## Limits

- `body` must not be empty. An HTML body with no visible text counts as empty.
- Up to **500,000 characters** in the body you send. The limit applies before
  conversion and sanitizing, not to the stored HTML.
- `title` is plain text, up to 255 characters.

## Displaying a body

The returned `body` is sanitized HTML, safe to render as HTML. To show it as plain
text, strip the tags and decode entities (such as `&amp;`).

## Other paste fields

| Field | Meaning |
|---|---|
| `password` (request) | Visitors must enter this password to read the paste. Stored as a hash; never returned. |
| `password_protected` (response) | Whether the paste has a password |
| `as_button` | Show links in the paste as buttons |
| `seen_nbr` | The paste's view counter |
| `status` | `active` for a normal paste. The create response returns `null`; read the paste to see its status. |
| `url` | The public paste page, `https://pasterlink.com/paste/{slug}` |
