# Rules for natural Vietnamese

Written for software and interview text.

## Translate the meaning, not the sentence

- Ask what the reader needs to know or do, then write what a Vietnamese speaker would say there.
- Avoid needless `bị` and `được`.
- Replace English metaphors and career phrases. Stiff: `bước tiếp theo của bạn`, `chuyển cuộc nói chuyện đi tiếp`.
- A design requirement ("it should sign in as the app") is `cần`, not `nên`.

## Drop English leftovers

- Needless `nó`, `một`, `của bạn`, and repeated `đó`, `này`.
- A standalone sentence does not need to open with `Và`.
- "X happens, and Y will" is a condition: use `nên`, `thì` or `lỡ ... thì`, not `và`.
- Give verbs their object: `hoàn thành` what, `bắt đầu` what.
- Give `này` something to point back to.

## Use the words developers say

- Keep core terms in English: message, queue, index, transaction, deploy, retry, team, traffic, full-time, immutable.
- Add the English term in brackets once, the first time, and only when the reader might search for it.
- A server is `sập`, not `chết`. A service `phát event` or `phản hồi`, it does not `trả lời`.
- `trên production` or `khi lên production`, not `ở production`.
- A credential chain is `chuỗi xác thực`. `ghép chuỗi` means string concatenation.
- Watch for second meanings: `hợp nhất` also means merge, `gửi lại` means resend.
- In trade-offs, label the gain `Ưu điểm` and the cost `Nhược điểm`.

## Rhythm

- Do not write several "[condition] thì [action]" sentences in a row. Start some with `Nếu` or `Khi`.
- Split a long sentence with a semicolon into two.

## Voice

- Explain to a colleague. Address the reader as `bạn`.
- In interface text, never use `mình` or `tôi`.
- An answer said aloud to an interviewer uses `em`, and `bên mình` for their company. It should not sound boastful or self-blaming: `chưa đủ nhanh` rather than `quá chậm`.
