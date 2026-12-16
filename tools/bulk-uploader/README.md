# PasterLink Bulk Uploader

A ready-to-run Python script that creates many pastes at once through the
[PasterLink API](../../README.md). It is the same uploader offered as a ZIP on
[pasterlink.com/docs/api](https://pasterlink.com/docs/api).

Requirements: Python 3.10+, a Creator Mode API key, and `pip install -r requirements.txt`.

## 1) Add your API key

Create a file named `api_key.txt` in this folder and paste your API key into it
(from Creator Dashboard → API Keys):

```
plk_live_your_real_key_here
```

`api_key.txt` is listed in this repository's `.gitignore`. Never commit it.

## 2) Choose an upload mode

### Simple mode (TXT)

Edit `upload.txt` with one paste body per line:

```
First paste body
Second paste body
```

### Advanced mode (CSV)

Edit `upload.csv` with a `title` and `body` column:

```
title,body
My first title,This is the body
,This paste has no title
```

> Title is optional. If it is blank, the paste will be created without a title.

`upload.txt` ships empty and `upload.csv` contains only the header row, so the script
uploads nothing until you add content. The script reads both files when they have
content, so empty the file you are not using.

## 3) Run the script

```
python main.py
```

## Rate limits

The API allows 60 requests per minute per API key. If it answers `429 Too Many Requests`, the script waits for the number of seconds in the `Retry-After` header and tries again, up to 5 times per paste. If the API still refuses, or asks for a wait longer than 120 seconds, the script stops and saves the results so far.

To continue after a stop, remove the entries that already appear in the output file from your input file, then run the script again. Otherwise those pastes are created twice.

## Output files

The script generates:

- `pasterlink.txt` (for TXT uploads)
- `pasterlink.csv` (for CSV uploads)

## Privacy

- Your API key stays on your machine.
- No data is collected by this script.
