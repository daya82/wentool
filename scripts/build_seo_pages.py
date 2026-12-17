#!/usr/bin/env python3
"""Generate S-tier SEO landing pages /tools/<tool-id>/ + og.png + sitemap.
Tool ids verified against index.html TOOLS (154 unique). Pages are static,
no JS, link back to homepage #<id> where the real tool runs."""
import html, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://daya82.github.io/wentool"
DATE = "2026-12-17"

# id, zh, en, desc_zh, desc_en, intro_zh, intro_en, steps_zh, steps_en, faq[(q,a)], faq_en[(q,a)], local(bool)
T = [
("img-compress","图片压缩","Image Compressor",
 "免费在线图片压缩：JPG/PNG 在浏览器本地压缩，文件不上传、免注册无水印，压缩前后大小一目了然。",
 "Free online image compressor. Shrink JPG/PNG locally in your browser — files never uploaded, no sign-up, no watermark.",
 "把大图压小再发微信、邮件或上传网站。WenTool 图片压缩在你的浏览器里完成：宽度超过 1920px 的图会等比缩到 1920px，并以 JPG 格式重新编码，页面直接显示压缩前后的 KB 数，确认变小了再下载。文件不经过任何服务器，证件照、合同截图也能放心压。",
 "Shrink big photos before emailing or uploading. WenTool compresses in your browser: images wider than 1920px are scaled down proportionally and re-encoded as JPG, with before/after sizes shown before you download. Nothing is uploaded to a server.",
 ["点击下方按钮打开工具，选择或拖入图片","等待本地压缩完成，查看压缩前后大小","点击下载保存压缩后的 JPG"],
 ["Open the tool below and pick or drop an image","Wait for local compression and check before/after sizes","Download the compressed JPG"],
 [("图片会上传到服务器吗？","不会。压缩全程在你的浏览器本地完成，文件不离开设备。"),
  ("压缩后是什么格式？透明背景还在吗？","输出为 JPG。PNG 的透明背景会变成实色，如需保留透明请用图片格式转换转 WebP，或用压到指定KB选 WebP。"),
  ("想压到正好 50KB 怎么办？","用本站的「图片压到指定KB」工具，滑杆选 1–500KB 任意目标大小。")],
 [("Are my images uploaded?","No. Compression runs entirely in your browser; files never leave your device."),
  ("What format is the output?","JPG. PNG transparency is flattened; use the image converter or compress-to-KB with WebP to keep transparency.")], True),

("img-to-kb","图片压到指定KB","Compress Image to Exact KB",
 "图片压到指定KB：滑杆选 1–500KB，20KB证件照/50KB/100KB快捷档，本地处理不上传，报名上传神器。",
 "Compress image to an exact KB size: pick 1–500KB with presets for 20KB ID photos, 50KB and 100KB. Local processing, no upload.",
 "报名、考试、证件照上传常卡「图片不能超过 50KB」。这个工具让你直接定目标：滑杆 1–500KB，或点 20KB 证件照、50KB、100KB、200KB 快捷档，选 JPG 或 WebP。它优先保持原尺寸降画质，实在压不到才自动降尺寸，并如实显示实际大小。全部在浏览器本地完成，证件照不上传。",
 "Upload forms often demand 'image under 50KB'. Set the exact target here: a 1–500KB slider plus 20KB ID-photo, 50KB, 100KB and 200KB presets, output as JPG or WebP. Dimensions are kept first; it downscales only if needed and reports the real final size. Everything runs locally — ID photos are never uploaded.",
 ["打开工具，拖动滑杆或选快捷档定目标 KB","选择输出格式 JPG 或 WebP，再选图片","查看实际大小，下载达标图片"],
 ["Open the tool and set the target KB with the slider or a preset","Choose JPG or WebP, then pick your image","Check the real size and download"],
 [("能压到 20KB 以下吗？","能，滑杆最低 1KB。但压得太小画面会糊，大照片建议至少 50KB，证件照 20KB 通常够用。"),
  ("压不到目标大小会怎样？","工具会先降画质、再自动降尺寸，并提示实际大小，不会假装达标。"),
  ("证件照会不会被上传？","不会，本地处理，文件不离开你的设备。")],
 [("Can it go below 20KB?","Yes, down to 1KB, but very small targets get blurry. ID photos usually work at 20KB; large photos look better at 50KB+."),
  ("Is my ID photo uploaded?","No. Processing is local; the file never leaves your device.")], True),

("img-convert","图片格式转换","Image Converter",
 "免费图片格式转换：PNG/JPG/WebP 互转，浏览器本地完成不上传，免注册无水印。",
 "Free image converter: PNG, JPG and WebP conversion in your browser. No upload, no sign-up, no watermark.",
 "PNG 太大想转 JPG、JPG 想转 WebP 省流量、截图要转 PNG 保清晰——选好目标格式、选图、自动下载，一步完成。转 JPG 时透明背景自动填白。转换在浏览器本地进行，图片不上传。",
 "Convert PNG to JPG to save space, JPG to WebP for the web, or anything to PNG for crisp screenshots. Pick the target format, pick the image, and the converted file downloads automatically. Transparency is filled white for JPG. All conversion is local.",
 ["打开工具，先选要转成的格式（PNG/JPG/WebP）","选择图片","转换完成自动下载"],
 ["Open the tool and choose the target format (PNG/JPG/WebP)","Pick your image","The converted file downloads automatically"],
 [("支持哪些格式互转？","输出支持 PNG、JPG、WebP 三种；输入为浏览器能打开的常见图片。"),
  ("转 JPG 后透明背景怎么办？","会自动填成白色背景。如需保留透明，请转 PNG 或 WebP。")],
 [("Which formats are supported?","Output PNG, JPG or WebP; input is any common image your browser can open."),
  ("What happens to transparency in JPG?","It is filled white. Choose PNG or WebP to keep transparency.")], True),

("pdf-merge","PDF 合并","Merge PDF",
 "免费 PDF 合并：多个 PDF 按顺序合成一个，浏览器本地处理不上传，免注册无水印无页数限制套路。",
 "Free PDF merger: combine multiple PDFs into one, locally in your browser. No upload, no sign-up, no watermark.",
 "把发票、合同、扫描件多个 PDF 合成一个再发送。按你选择文件的顺序依次拼接全部页面，生成一个新 PDF 直接下载。合并在浏览器本地完成，合同类文件不经过服务器。",
 "Combine invoices, contracts or scans into a single PDF. Pages are appended in the order you select the files, and the merged PDF downloads directly. Merging happens locally in your browser, so sensitive documents never touch a server.",
 ["打开工具，一次选择多个 PDF（顺序即合并顺序）","等待本地合并完成","自动下载合并后的 PDF"],
 ["Open the tool and select multiple PDFs (selection order = merge order)","Wait for local merging","The merged PDF downloads automatically"],
 [("合并顺序怎么控制？","按选择文件时的顺序拼接。选错顺序重新选一次即可。"),
  ("文件会上传吗？","不会，本地合并，适合合同、发票等敏感文件。")],
 [("How is merge order decided?","Files are appended in the order you select them; re-select to change it."),
  ("Are files uploaded?","No, merging is local — safe for contracts and invoices.")], True),

("pdf-compress","PDF 压缩","Compress PDF",
 "免费 PDF 压缩：浏览器本地重打包减小体积，文件不上传免注册，并如实显示压缩前后大小。",
 "Free PDF compressor: repack PDFs locally in your browser to reduce size, with honest before/after sizes. No upload.",
 "PDF 太大发不出去时先试它：工具在浏览器本地把 PDF 重新打包（对象流压缩），并显示压缩前后的 KB 数。说实话：对文字型、结构冗余的 PDF 效果明显；对扫描图片型 PDF，体积主要在图片里，重打包只能小幅减小——页面会如实显示结果，压不动不会假装成功。文件不上传。",
 "When a PDF is too big to send, try this first: it repacks the PDF locally with object-stream compression and shows before/after sizes. Honestly: it works well on text-based PDFs; scan-heavy PDFs are mostly image data, so gains are small — the result size is shown truthfully either way. Nothing is uploaded.",
 ["打开工具，选择 PDF","等待本地重打包，查看压缩前后大小","自动下载压缩后的 PDF"],
 ["Open the tool and pick a PDF","Wait for local repacking and check before/after sizes","The compressed PDF downloads automatically"],
 [("为什么我的 PDF 几乎没变小？","扫描件、图片型 PDF 的体积在图片数据里，重打包压缩空间小。可先把页面转图片压缩后再合成 PDF。"),
  ("文件会上传吗？","不会，本地处理。")],
 [("Why did my PDF barely shrink?","Scanned/image PDFs are mostly image data; repacking can only do so much. Try converting pages to images, compressing them, then rebuilding a PDF."),
  ("Are files uploaded?","No, processing is local.")], True),

("img-pdf","图片转 PDF","Images to PDF",
 "免费图片转 PDF：多张 PNG/JPG/WebP/GIF 合成一个 PDF，浏览器本地完成不上传，免注册无水印。",
 "Free images to PDF: combine multiple PNG/JPG/WebP/GIF images into one PDF, locally in your browser. No upload.",
 "把多张照片、扫描图、截图按顺序合成一个 PDF 再发送或打印。支持 PNG、JPG、WebP、GIF 多选，一次合成。全部在浏览器本地完成，图片不上传。",
 "Turn photos, scans or screenshots into a single PDF in order, ready to send or print. Select multiple PNG, JPG, WebP or GIF images at once. Everything runs locally; images are never uploaded.",
 ["打开工具，一次选择多张图片（顺序即页序）","等待本地合成","下载生成的 PDF"],
 ["Open the tool and select multiple images (order = page order)","Wait for local conversion","Download the generated PDF"],
 [("支持哪些图片格式？","PNG、JPG、WebP、GIF 均可，多张一次合成一个 PDF。"),
  ("图片会上传吗？","不会，本地合成。")],
 [("Which image formats work?","PNG, JPG, WebP and GIF; multiple images become one PDF."),
  ("Are images uploaded?","No, conversion is local.")], True),

("pdf-img","PDF 转图片","PDF to Images",
 "免费 PDF 转图片：每页导出高清 PNG，浏览器本地渲染不上传，免注册无水印（最多前20页）。",
 "Free PDF to images: export each page as a high-resolution PNG, rendered locally in your browser. No upload (first 20 pages).",
 "把 PDF 每页变成 PNG 图片，方便发微信、贴文档、做封面。工具在浏览器本地以 2 倍分辨率渲染，每页一个下载按钮。一次最多导出前 20 页；文件不上传，适合合同、课件截图。",
 "Turn each PDF page into a PNG for sharing or embedding. Pages render locally at 2x resolution, each with its own download button, up to the first 20 pages. Files are never uploaded.",
 ["打开工具，选择 PDF","等待逐页渲染成 PNG","逐页点击下载需要的图片"],
 ["Open the tool and pick a PDF","Wait for pages to render as PNG","Download the pages you need"],
 [("一次能转多少页？","最多导出前 20 页。更长的 PDF 可先用 PDF 提取页拆分再转。"),
  ("图片清晰吗？","以 2 倍分辨率渲染导出 PNG，日常分享和贴文档足够清晰。")],
 [("How many pages at once?","Up to the first 20 pages. Split longer PDFs first with the extract-pages tool."),
  ("How sharp are the images?","Rendered at 2x resolution as PNG — plenty for sharing and documents.")], True),

("dev-qr","二维码生成","QR Code Generator",
 "免费二维码生成：链接/文本一键转二维码，浏览器本地生成，免注册无水印不过期。",
 "Free QR code generator: turn links or text into a QR code locally in your browser. No sign-up, no watermark, never expires.",
 "输入链接或任意文本，一键生成 220×220 二维码。生成的是静态码：内容直接编码在图里，不经过跳转服务器，不会过期、没有扫描次数限制。本地生成，文本不上传。生成后长按或右键保存图片即可使用。",
 "Enter a link or any text and get a 220x220 QR code instantly. It is a static code — content is encoded in the image itself, with no redirect server, no expiry and no scan limits. Generated locally; long-press or right-click to save the image.",
 ["打开工具，输入链接或文本","点击生成","长按或右键保存二维码图片"],
 ["Open the tool and enter a link or text","Click Generate","Long-press or right-click to save the QR image"],
 [("二维码会过期吗？","不会。静态码内容就在图里，不依赖任何服务器，永久有效。"),
  ("能生成 WiFi、名片二维码吗？","可以，把对应格式的文本粘贴进来即可生成；普通链接和文字直接输入。")],
 [("Does the QR code expire?","No. Static codes encode content in the image and never expire."),
  ("Can it make WiFi or contact codes?","Yes — paste the formatted text and generate; plain links and text work directly.")], True),

("txt-count","字数统计","Word Counter",
 "免费字数统计：字符数、汉字数、英文单词数、行数一键统计，本地处理不上传，写稿投稿必备。",
 "Free word counter: characters, Chinese characters, English words and lines counted instantly, locally. No upload.",
 "粘贴文本立刻出四项统计：总字符数、汉字数、英文单词数、行数。写作文、公众号稿、论文摘要、投稿简介时对字数要求最方便。文本只在浏览器本地统计，不上传，稿件放心贴。",
 "Paste text and instantly get four counts: total characters, Chinese characters, English words and lines. Handy for essays, articles, abstracts and submission limits. Counting is local — your draft is never uploaded.",
 ["打开工具，粘贴或输入文本","立即查看字符/汉字/单词/行数统计"],
 ["Open the tool and paste or type your text","See character, Chinese-character, word and line counts instantly"],
 [("汉字和英文单词分开统计吗？","分开。汉字按汉字个数计，英文按单词个数计，总字符含标点空格。"),
  ("文本会上传吗？","不会，本地统计。")],
 [("Are Chinese and English counted separately?","Yes: Chinese characters and English words are counted separately, plus total characters including punctuation."),
  ("Is my text uploaded?","No, counting is local.")], True),

("dev-base64","Base64 编解码","Base64 Encode/Decode",
 "免费 Base64 编解码：文本与 Base64 互转，支持中文，自动识别方向，浏览器本地完成不上传。",
 "Free Base64 encode/decode for text, with Chinese support and auto direction detection. Local, no upload.",
 "粘贴普通文本自动编码成 Base64，粘贴 Base64 自动解码回原文，支持中文不乱码。开发调试、接口参数、配置串处理常用。全部在浏览器本地完成，内容不上传。",
 "Paste plain text to encode it as Base64, or paste Base64 to decode it back — direction is detected automatically and Chinese text is handled correctly. Useful for debugging APIs and config strings. All local, nothing uploaded.",
 ["打开工具，粘贴文本或 Base64 串","自动识别方向并输出结果","复制结果使用"],
 ["Open the tool and paste text or a Base64 string","Direction is auto-detected and the result shown","Copy the result"],
 [("支持中文吗？","支持，中文编码解码不乱码。"),
  ("需要手动选编码还是解码吗？","不用，工具自动识别：是 Base64 就解码，不是就编码。")],
 [("Does it support Chinese?","Yes, Chinese encodes and decodes without garbling."),
  ("Do I choose encode or decode?","No, it auto-detects: Base64 input is decoded, anything else is encoded.")], True),

("dev-uuid","UUID 生成","UUID Generator",
 "免费 UUID 生成器：一次生成 10 个随机 UUID v4，浏览器本地生成，免注册即开即用。",
 "Free UUID generator: 10 random UUID v4 values at once, generated locally in your browser. No sign-up.",
 "打开即生成 10 个标准 UUID v4，点一下再换一批。基于浏览器 crypto.randomUUID() 本地生成，适合数据库主键、测试数据、请求 ID。免注册，不上传。",
 "Open it and get 10 standard UUID v4 values instantly; click for a fresh batch. Generated locally with crypto.randomUUID(), ideal for database keys, test data and request IDs. No sign-up, nothing uploaded.",
 ["打开工具，自动生成 10 个 UUID","复制需要的，或点击生成换一批"],
 ["Open the tool — 10 UUIDs are generated automatically","Copy what you need, or click Generate for a new batch"],
 [("生成的是哪个版本？","UUID v4 随机版，浏览器 crypto.randomUUID() 生成。"),
  ("会重复吗？","v4 随机空间极大，实际使用中可视为不重复。")],
 [("Which UUID version?","Random UUID v4 via crypto.randomUUID()."),
  ("Could they collide?","The v4 random space is huge; collisions are negligible in practice.")], True),

("dev-password","强密码生成","Strong Password Generator",
 "免费强密码生成：一次生成 8 个 16 位随机强密码，含大小写数字符号，浏览器本地生成不上传。",
 "Free strong password generator: 8 random 16-character passwords with letters, digits and symbols, generated locally.",
 "打开即生成 8 个 16 位强密码，含大小写字母、数字和符号，并避开易混淆字符（如 l、I、O、0）。使用浏览器加密随机数本地生成，密码不经过任何服务器——生成后请存入你的密码管理器，不要截图外发。",
 "Get 8 strong 16-character passwords instantly, mixing upper/lowercase letters, digits and symbols while avoiding look-alike characters (l, I, O, 0). Generated locally with cryptographic randomness and never sent anywhere — store them in your password manager.",
 ["打开工具，自动生成 8 个强密码","挑一个复制，存入密码管理器","不满意点生成换一批"],
 ["Open the tool — 8 passwords are generated automatically","Copy one into your password manager","Click Generate for a new batch if needed"],
 [("密码会上传或被记录吗？","不会。本地用加密随机数生成，关掉页面即消失，请自行保存。"),
  ("16 位够安全吗？","大小写+数字+符号的 16 位随机密码，暴力破解在现实中不可行；每个账号用不同密码更重要。")],
 [("Are passwords uploaded or logged?","No. They are generated locally with cryptographic randomness and vanish when you close the page."),
  ("Is 16 characters enough?","A random 16-char mix of cases, digits and symbols is infeasible to brute-force; using a unique one per account matters most.")], True),

("dev-timestamp","时间戳转换","Timestamp Converter",
 "免费时间戳转换：Unix 时间戳（秒）转本地时间和 ISO 时间，浏览器本地完成，开发调试必备。",
 "Free timestamp converter: Unix timestamp (seconds) to local time and ISO format, locally in your browser.",
 "输入 Unix 时间戳（秒），立刻得到本地时间和 ISO 8601 时间两种格式，默认填当前时间戳。查日志、调试接口、对时间点时最顺手。本地转换，不上传。",
 "Enter a Unix timestamp in seconds and get both local time and ISO 8601 format instantly; it starts pre-filled with the current timestamp. Handy for logs and API debugging. Conversion is local.",
 ["打开工具，输入时间戳（秒）","点击转换，查看本地时间与 ISO 时间"],
 ["Open the tool and enter a timestamp in seconds","Click Convert to see local and ISO time"],
 [("支持毫秒时间戳吗？","输入框按秒计算。毫秒时间戳去掉最后 3 位（除以 1000）再输入。"),
  ("显示的是哪个时区？","本地时间按你的设备时区显示，同时给出 UTC 的 ISO 时间对照。")],
 [("Millisecond timestamps?","The input is in seconds; drop the last 3 digits of a millisecond timestamp first."),
  ("Which timezone is shown?","Local time uses your device timezone, with UTC ISO time shown alongside.")], True),

("u-bmi","BMI 计算","BMI Calculator",
 "免费 BMI 计算器：输入身高体重算 BMI 并按中国标准判定偏瘦/正常/偏胖/肥胖，本地计算不上传。",
 "Free BMI calculator: enter height and weight for your BMI with category, calculated locally. No upload.",
 "输入身高（cm）和体重（kg），立刻算出 BMI 并给出判定：低于 18.5 偏瘦，18.5–24 正常，24–28 偏胖，28 以上肥胖（中国成人标准）。本地计算，数据不上传。BMI 只是粗略参考，肌肉量高的人会被高估，健康判断请结合体脂和医生意见。",
 "Enter height (cm) and weight (kg) to get your BMI and category instantly: under 18.5 underweight, 18.5–24 normal, 24–28 overweight, 28+ obese (Chinese adult standard). Calculated locally. BMI is a rough guide — muscular people score high; consult a doctor for health decisions.",
 ["打开工具，输入身高 cm 和体重 kg","查看 BMI 数值与判定"],
 ["Open the tool and enter height in cm and weight in kg","See your BMI value and category"],
 [("BMI 判定标准是什么？","中国成人标准：<18.5 偏瘦，18.5–24 正常，24–28 偏胖，≥28 肥胖。"),
  ("数据会上传吗？","不会，本地计算。")],
 [("What standard is used?","Chinese adult standard: <18.5 underweight, 18.5–24 normal, 24–28 overweight, ≥28 obese."),
  ("Is my data uploaded?","No, calculation is local.")], True),

("ai-image","免费生图","Free AI Image Generator",
 "免费 AI 生图：免登录不要 key，两家免费生图同台对比（Pollinations + AI Horde），输入提示词直接生成。",
 "Free AI image generation with no sign-up and no API key: two free providers side by side (Pollinations + AI Horde).",
 "输入提示词，两家免费生图服务同台生成、并排对比：Pollinations 出图快（约数秒，带小水印），AI Horde 是志愿者算力排队生成、等待更久但实时显示进度。免登录、不要 key、不用绑卡。注意：提示词会发送给第三方免费服务处理，不要输入隐私内容；免费服务有限流和高峰排队，失败重试即可。",
 "Type a prompt and two free image providers generate side by side: Pollinations is fast (seconds, small watermark); AI Horde uses volunteer GPUs with a queue and live progress. No sign-up, no key, no card. Note: prompts are sent to third-party free services — don't include private content; rate limits and queues apply, just retry on failure.",
 ["打开工具，输入英文或中文提示词","点击生成，两家并排出图对比","保存喜欢的那张"],
 ["Open the tool and enter a prompt","Click generate and compare both results side by side","Save the one you like"],
 [("真的免费吗？要注册吗？","免费、免登录、不要 key。靠第三方免费额度，限流时可能排队或失败，重试即可。"),
  ("提示词会发到哪里？","发送给 Pollinations / AI Horde 第三方服务生成图片，不要输入隐私内容。")],
 [("Is it really free? Sign-up needed?","Free, no sign-up, no key. It uses third-party free tiers, so queues or retries can happen."),
  ("Where does my prompt go?","To Pollinations / AI Horde to generate the image. Don't include private content.")], False),

("ai-arena","免费大模型竞技场","Free AI Arena",
 "免费大模型竞技场：免登录不要 key，4 家免费大模型同台回答同一问题并排对比投票。",
 "Free AI arena: no sign-up, no key — 4 free LLMs answer the same question side by side for comparison and voting.",
 "同一个问题，4 家免费大模型（Kilo、Pollinations、AI Horde、OVH 提供的开源模型）同台回答，并排看谁答得好，还能投票。免登录、不要 key、不用绑卡。说清楚：这是第三方开源模型，不是 GPT/Claude；免费服务有限流，个别家可能超时或答非所问，这正是同台对比的意义。问题会发送给第三方服务，不要输入隐私内容。",
 "One question, four free LLMs (open models via Kilo, Pollinations, AI Horde and OVH) answering side by side — compare and vote. No sign-up, no key, no card. To be clear: these are third-party open models, not GPT/Claude; free tiers have rate limits and occasional timeouts, which is exactly why side-by-side comparison helps. Questions go to third-party services — keep private content out.",
 ["打开工具，输入你的问题","4 家模型并排生成回答","对比质量，投票选出最好的"],
 ["Open the tool and ask your question","Four models answer side by side","Compare quality and vote for the best"],
 [("要注册或填 API key 吗？","都不用。打开就能问，靠第三方免费额度，限流时个别模型可能失败。"),
  ("是 GPT 或 Claude 吗？","不是，是第三方提供的开源大模型。质量与顶级闭源模型有差距，但免费免登录。")],
 [("Sign-up or API key needed?","Neither. It runs on third-party free tiers; individual models may occasionally fail under rate limits."),
  ("Is it GPT or Claude?","No — third-party open models. Below top closed models in quality, but free with no sign-up.")], False),
]

CSS = """*{box-sizing:border-box}body{margin:0;font-family:-apple-system,'PingFang SC','Microsoft YaHei',sans-serif;background:linear-gradient(135deg,#dbeafe,#ede9fe 55%,#fce7f3);color:#17233b;line-height:1.7}
main{max-width:760px;margin:0 auto;padding:28px 18px 48px}
.card{background:rgba(255,255,255,.72);border:1px solid rgba(255,255,255,.8);border-radius:24px;padding:26px 24px;box-shadow:0 10px 34px rgba(49,46,129,.15);margin-bottom:16px}
h1{font-size:30px;margin:0 0 4px}h2{font-size:19px;margin:0 0 10px}.en{color:#43536e}
.btn{display:inline-block;background:linear-gradient(120deg,#f97316,#ec4899);color:#fff;text-decoration:none;font-weight:700;font-size:18px;padding:14px 30px;border-radius:16px;margin:14px 0 6px}
.badge{display:inline-block;background:#ede9fe;color:#6d28d9;border-radius:999px;padding:2px 12px;font-size:13px;margin-right:6px}
ol{padding-left:22px}details{border-top:1px solid #e5e7eb;padding:10px 0}summary{font-weight:600;cursor:pointer}
a{color:#6d28d9}.rel a{display:inline-block;margin:4px 8px 4px 0}footer{font-size:13px;color:#43536e;text-align:center}
@media(prefers-color-scheme:dark){body{background:linear-gradient(150deg,#0b1026,#2a1656);color:#f2f0ff}.card{background:rgba(38,34,78,.6);border-color:rgba(196,181,253,.3)}.en,footer{color:#c3bdf0}a{color:#c4b5fd}details{border-color:#3b3670}.badge{background:#2a1656;color:#c4b5fd}}"""

def esc(s): return html.escape(s, quote=True)

def page(t, all_t):
    tid, zh, en, dz, de, iz, ie, sz, se, faq, faqe, local = t
    url = f"{BASE}/tools/{tid}/"
    tool_url = f"{BASE}/#{tid}"
    title = f"{zh}免费在线 - {en} | WenTool 文工具"
    desc = dz
    faq_all = faq + faqe
    ld = [
        {"@context":"https://schema.org","@type":"WebApplication","name":f"{zh} {en}",
         "url":tool_url,"applicationCategory":"UtilitiesApplication","operatingSystem":"Any",
         "offers":{"@type":"Offer","price":"0","priceCurrency":"USD"},"description":de},
        {"@context":"https://schema.org","@type":"FAQPage","mainEntity":[
            {"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in faq_all]},
        {"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[
            {"@type":"ListItem","position":1,"name":"WenTool 文工具","item":BASE+"/"},
            {"@type":"ListItem","position":2,"name":zh,"item":url}]},
    ]
    rel = [x for x in all_t if x[0] != tid]
    # deterministic related: same-ish neighbours, take 6 rotating by index
    i = [x[0] for x in all_t].index(tid)
    rel = [all_t[(i+k) % len(all_t)] for k in range(1,7)]
    badges = ("<span class='badge'>免费 Free</span><span class='badge'>免注册 No sign-up</span>"
              + ("<span class='badge'>文件不上传 Files never uploaded</span>" if local
                 else "<span class='badge'>免 key No API key</span>"))
    steps_zh = "".join(f"<li>{esc(s)}</li>" for s in sz)
    steps_en = "".join(f"<li>{esc(s)}</li>" for s in se)
    faq_html = "".join(f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q,a in faq)
    faqe_html = "".join(f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q,a in faqe)
    rel_html = "".join(f"<a href='../{r[0]}/'>{esc(r[1])} {esc(r[2])}</a>" for r in rel)
    return f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website"><meta property="og:site_name" content="WenTool 文工具">
<meta property="og:title" content="{esc(zh)}免费在线 | WenTool">
<meta property="og:description" content="{esc(dz)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}/og.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{esc(en)} Free Online | WenTool">
<meta name="twitter:description" content="{esc(de)}"><meta name="twitter:image" content="{BASE}/og.png">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<style>{CSS}</style></head><body><main>
<nav><a href="../../">← WenTool 文工具 · 154个免费工具</a></nav>
<section class="card">
<h1>{esc(zh)} <span class="en">{esc(en)}</span></h1>
<p>{badges}</p>
<p>{esc(iz)}</p>
<p class="en" lang="en">{esc(ie)}</p>
<a class="btn" href="{tool_url}">立即使用{esc(zh)} →</a>
<p class="en"><a href="{tool_url}">Open the free {esc(en)} tool →</a></p>
</section>
<section class="card"><h2>怎么用 · How to use</h2>
<ol>{steps_zh}</ol><ol class="en" lang="en">{steps_en}</ol></section>
<section class="card"><h2>常见问题 · FAQ</h2>{faq_html}{faqe_html}</section>
<section class="card rel"><h2>相关免费工具 · Related tools</h2>{rel_html}
<p><a href="../../">查看全部 154 个免费工具 All 154 free tools →</a></p></section>
<footer>WenTool 文工具 — 154个免费工具，免注册无水印{ "，文件本地处理不上传" if local else ""}。<br>
<span lang="en">154 free tools, no sign-up, no watermark.</span></footer>
</main></body></html>
"""

def make_og():
    from PIL import Image, ImageDraw, ImageFont
    W,H = 1200,630
    img = Image.new("RGB",(W,H))
    px = img.load()
    stops = [(0,(56,150,255)),(0.38,(167,139,250)),(0.68,(249,168,212)),(1,(253,186,116))]
    for x in range(W):
        t = x/(W-1)
        for (t0,c0),(t1,c1) in zip(stops, stops[1:]):
            if t0 <= t <= t1:
                f = (t-t0)/(t1-t0); col = tuple(int(c0[i]+(c1[i]-c0[i])*f) for i in range(3)); break
        for y in range(H):
            px[x,y] = col
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([70,90,W-70,H-90], radius=48, fill=(255,255,255,215))
    cjk = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
    def font(sz): return ImageFont.truetype(cjk, sz)
    d.text((W//2,180),"WenTool 文工具",font=font(92),fill=(23,35,59),anchor="mm")
    d.text((W//2,300),"154个免费工具 · 文件不上传",font=font(54),fill=(109,40,217),anchor="mm")
    d.text((W//2,385),"154 Free Tools — Files Never Uploaded",font=font(42),fill=(67,83,110),anchor="mm")
    d.text((W//2,470),"图片压到指定KB · PDF · 免费AI竞技场 · 提示词工坊",font=font(36),fill=(67,83,110),anchor="mm")
    img.save(os.path.join(ROOT,"og.png"), optimize=True)

def main():
    # verify ids exist in index.html
    idx = open(os.path.join(ROOT,"index.html"),encoding="utf-8").read()
    real = set(re.findall(r"\{id:'([^']+)',cat:", idx))
    assert len(real) == 154, len(real)
    for t in T:
        assert t[0] in real, f"unknown tool id {t[0]}"
    for t in T:
        d = os.path.join(ROOT,"tools",t[0]); os.makedirs(d, exist_ok=True)
        open(os.path.join(d,"index.html"),"w",encoding="utf-8").write(page(t,T))
    make_og()
    urls = [BASE+"/"] + [f"{BASE}/tools/{t[0]}/" for t in T]
    sm = ['<?xml version="1.0" encoding="UTF-8"?>',
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for i,u in enumerate(urls):
        pr = "1.0" if i==0 else "0.8"
        sm.append(f"<url><loc>{u}</loc><lastmod>{DATE}</lastmod><changefreq>weekly</changefreq><priority>{pr}</priority></url>")
    sm.append("</urlset>")
    open(os.path.join(ROOT,"sitemap.xml"),"w",encoding="utf-8").write("\n".join(sm)+"\n")
    print(f"pages={len(T)} sitemap_urls={len(urls)} og=og.png")

if __name__ == "__main__":
    main()
