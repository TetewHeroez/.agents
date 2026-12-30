# Central Agent Skills (`.agents`)

Repositori pusat untuk menyimpan dan menyinkronkan *agent skills* lintas perangkat (Windows) yang dibaca otomatis oleh *coding agent* seperti Google Antigravity, Codex, Gemini CLI, Cursor, dan Claude Code melalui direktori default `~/.agents/skills/`.

## Struktur Direktori

```text
.agents/
├── skills/
├── .gitignore
└── README.md
```

* `skills/`: Seluruh skill global yang aktif melalui mekanisme *progressive disclosure* (agen memuat `name` dan `description` di awal sesi, lalu membaca `SKILL.md` lengkap hanya saat relevan).
* `.skill-lock.json`: File pelacakan lokal milik `npx skills` (diabaikan oleh Git melalui `.gitignore`).

## Daftar Skill Terpasang (21 Skill)

### 1. Matematika & Akademik (6)
*Dipasang manual (di luar `.skill-lock.json`).*

| Skill | Sumber | Fokus Utama | Kustomisasi Trigger |
| :--- | :--- | :--- | :--- |
| `proof-audit` | Lokal / manual | Audit klaim, bukti, derivasi, dan revisi matematis terfokus | Bawaan |
| `proofread-math` | Lokal / manual | Proofreading konservatif prosa matematika & LaTeX (menjaga notasi dan bukti) | Bawaan |
| `referee` | Lokal / manual | Review menyeluruh satu naskah matematika layaknya *referee* jurnal | Bawaan |
| `literature-check` | Lokal / manual | Verifikasi teorema/hipotesis dari sumber eksternal & *caching* referensi | Disambiguasi (`bibtex-hygiene`, `citation-verification`) |
| `bibtex-hygiene` | Kalaris Labs (manual) | Linting, deduplikasi, normalisasi kapitalisasi akronim, dan pembersihan `.bib` | Disambiguasi (`citation-verification`, `literature-check`) |
| `citation-verification` | Kalaris Labs (manual) | Verifikasi eksistensi DOI/sitasi via Crossref, DataCite, OpenAlex, arXiv & Retraction Watch | Disambiguasi (`bibtex-hygiene`, `literature-check`) |

### 2. UI & Frontend Design (2)

| Skill | Sumber (`npx skills`) | Fokus Utama | Kustomisasi Trigger |
| :--- | :--- | :--- | :--- |
| `impeccable` | `pbakaus/impeccable` | Skill default utama untuk UI/UX web app, dashboard, komponen, redesign, dan audit | Disambiguasi terhadap `design-taste-frontend` & `antislop` |
| `design-taste-frontend` | `Leonxlnx/taste-skill` | Pembuatan website *greenfield* berarahan seni (landing page/portofolio dari nol) | Disambiguasi terhadap `impeccable` & `antislop` |

### 3. Antislop Guardrail Suite (7)
*Dipasang dari `miqdadbadjuber/anti-slop` via `npx skills`.*

| Skill | Fokus Utama | Kustomisasi Trigger |
| :--- | :--- | :--- |
| `antislop` | Rulebook inti & *Delivery Gate* (`during`/`after`) | Dikunci hanya aktif saat dipanggil eksplisit |
| `antislop-ui` | Layout, warna, komponen, animasi, performa UI | Disambiguasi terhadap `impeccable` & `design-taste-frontend` |
| `antislop-copywriting` | Audit *headline*, CTA, dan klaim pemasaran | Disambiguasi terhadap skill prosa umum & `taste-copywriting` |
| `antislop-human` | Aksesibilitas, kontras warna (WCAG), navigasi keyboard | Disambiguasi terhadap `impeccable` |
| `antislop-layoutmobile` | Responsivitas mobile, *breakpoint*, *overflow*, *tap target* | Disambiguasi terhadap `impeccable` |
| `antislop-code` | Pembersihan komentar kode bergaya *AI slop* | Disambiguasi |
| `antislop-pixel` | Pengukuran referensi screenshot/link/video menjadi HTML/CSS atau `design.md` | Disambiguasi |

### 4. Penulisan & Copywriting Bahasa Inggris (5)
*Seluruh skill di kategori ini telah didisambiguasi agar tidak mengganggu naskah matematika/LaTeX (`proofread-math`).*

| Skill | Sumber | Fokus Utama | Kustomisasi Trigger |
| :--- | :--- | :--- | :--- |
| `avoid-ai-writing` | `conorbronsdon/avoid-ai-writing` (`npx skills`) | Audit sistematis (`detect`/`structure`), profil suara (`technical`, dll.), edit multi-pass | Disambiguasi |
| `humanizer` | `blader/humanizer` (`npx skills`) | Rewrite alami sesuai sampel tulisan pengguna sambil menjaga fakta & kutipan | Disambiguasi |
| `no-ai-slop` | `petergyang/no-ai-slop` (`npx skills`) | Penajaman editorial ringan dengan ringkasan *What changed* | Disambiguasi |
| `stop-slop` | `hardikpandya/stop-slop` (manual) | Drafting prosa baru atau pemangkasan ketat dengan skor 1–10 | Disambiguasi |
| `taste-copywriting` | `Leonxlnx/taste-skill` (`npx skills`) | *Microcopy* antarmuka/website (tombol, form, menu, pesan error) | Disambiguasi |

### 5. Utilitas (1)

| Skill | Sumber | Fokus Utama | Kustomisasi Trigger |
| :--- | :--- | :--- | :--- |
| `find-skills` | `vercel-labs/skills` (`npx skills`) | Mencari dan memasang skill baru dari ekosistem *agent skills* | Bawaan |

## Pemeliharaan & Sinkronisasi

### Sinkronisasi di Perangkat Baru
```powershell
git clone <URL_REPO_GITHUB> "$HOME\.agents"
```

Jika folder `$HOME\.agents` sudah ada sebelumnya:
```powershell
cd "$HOME\.agents"
git init
git remote add origin <URL_REPO_GITHUB>
git fetch origin
git checkout -f main
```

### Memperbarui Skill Tanpa Kehilangan Kustomisasi
Sebagian besar `description` di *frontmatter* `SKILL.md` telah dimodifikasi agar tidak terjadi *false trigger*. Jika menjalankan pembaruan dari repo hulu (misalnya lewat `npx skills update`), **selalu periksa perubahan terlebih dahulu**:

```powershell
git -C "$HOME\.agents" diff -- "skills/*/SKILL.md"
```

Gunakan `git checkout -p` atau kembalikan bagian `description` jika pembaruan hulu menimpa aturan disambiguasi lokal.

### Catatan Ukuran Repositori
Folder `skills/design-taste-frontend/` menyumbang porsi file terbesar di repositori ini (~3.500+ file aset dan skrip). Jika suatu saat proses `clone`/`pull` terasa berat dan skill ini jarang dipakai, pertimbangkan untuk mengeluarkannya dari pelacakan Git dan menginstalnya secara lokal hanya saat dibutuhkan.
