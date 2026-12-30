# Central Agent Skills (`.agents`)

Repositori pusat untuk menyimpan dan menyinkronkan *agent skills* lintas perangkat (Windows) yang dibaca otomatis oleh *coding agent* seperti Google Antigravity, Codex, Gemini CLI, Cursor, dan Claude Code melalui direktori default `~/.agents/skills/`.

## Struktur Direktori

```text
.agents/
├── skills/
├── overrides/
│   └── descriptions.json
├── scripts/
│   ├── install-external.ps1
│   ├── sync-usage.ps1
│   ├── sync_overrides.py
│   ├── track_skill.py
│   └── update-skills.ps1
├── usage/
│   └── <DEVICE_NAME>.jsonl
├── external-skills.json
├── .gitignore
└── README.md
```

* `skills/`: Seluruh skill global yang aktif melalui mekanisme *progressive disclosure*.
* `external-skills.json`: Daftar manifest skill eksternal yang tidak di-commit ke Git (misalnya karena ukuran aset besar atau opsional) agar tetap bisa dipasang ulang secara terpusat di tiap perangkat.
* `overrides/descriptions.json`: Sumber kebenaran (*lock*) untuk `description` frontmatter kustom hasil disambiguasi agar tidak hilang saat update atau install ulang.
* `scripts/`: Skrip utilitas zero-dependency (Python stdlib & PowerShell) untuk instalasi skill eksternal, proteksi update, dan pencatatan frekuensi pemakaian skill.
* `usage/`: Log pemakaian per perangkat (`<DEVICE_NAME>.jsonl`, append-only) agar sinkronisasi Git antar perangkat bebas *merge conflict*.
* `.skill-lock.json`: File pelacakan lokal milik `npx skills` (diabaikan oleh Git melalui `.gitignore`).

## Daftar Skill Terpasang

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

### 2. UI & Frontend Design (1 di repo, 1 opsional lokal)

| Skill | Sumber (`npx skills`) | Status di Repo | Fokus Utama |
| :--- | :--- | :--- | :--- |
| `impeccable` | `pbakaus/impeccable` | Di-track Git | Skill default utama untuk UI/UX web app, dashboard, komponen, redesign, dan audit |
| `design-taste-frontend` | `Leonxlnx/taste-skill` | Diabaikan (`.gitignore`) | Pembuatan website *greenfield* dari nol (~3.500+ file aset; install lokal saja saat butuh) |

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

## Pemeliharaan & Utilitas

### Pasang Skill Eksternal (Non-Vendored / `.gitignore`)
Skill berukuran besar atau opsional dicatat di `external-skills.json` dan dipasang ulang per perangkat melalui skrip generik (otomatis memastikan entri `.gitignore` dan mengembalikan `description` dari `overrides/descriptions.json`):

```powershell
& "$HOME\.agents\scripts\install-external.ps1" -List
& "$HOME\.agents\scripts\install-external.ps1"
& "$HOME\.agents\scripts\install-external.ps1" -Name design-taste-frontend
```

Untuk menambahkan skill eksternal baru di masa depan, cukup tambahkan entri baru ke array `skills` di `external-skills.json` lalu jalankan `install-external.ps1`.

### Update Skill Tanpa Kehilangan Kustomisasi `description`
Gunakan skrip wrapper berikut alih-alih menjalankan `npx skills update` sendirian:

```powershell
& "$HOME\.agents\scripts\update-skills.ps1"
```

Atau jalankan secara terpisah:

```powershell
python "$HOME\.agents\scripts\sync_overrides.py" snapshot
python "$HOME\.agents\scripts\sync_overrides.py" check
python "$HOME\.agents\scripts\sync_overrides.py" apply
```

* `snapshot`: Menyimpan `description` saat ini dari semua `SKILL.md` ke `overrides/descriptions.json` (jalankan setelah kamu sengaja mengubah deskripsi).
* `check`: Mendeteksi apakah ada `description` yang tertimpa update hulu.
* `apply`: Mengembalikan `description` dari `overrides/descriptions.json` ke masing-masing `SKILL.md` tanpa mengubah isi panduan terbarunya.

### Pelacakan Frekuensi Pemakaian Skill (Multi-Device)
Setiap perangkat hanya menulis ke filenya sendiri di `usage/<HOSTNAME>.jsonl` sehingga aman di-`git pull` dan `git push` tanpa konflik:

```powershell
python "$HOME\.agents\scripts\track_skill.py" log proof-audit --source antigravity
python "$HOME\.agents\scripts\track_skill.py" report
python "$HOME\.agents\scripts\track_skill.py" report --days 30
```

Untuk menyinkronkan log `usage/*.jsonl` (stage khusus `usage/*.jsonl`, commit, `fetch` + `rebase --autostash`, lalu push bila ada commit baru):

```powershell
& "$HOME\.agents\scripts\sync-usage.ps1" -DryRun
& "$HOME\.agents\scripts\sync-usage.ps1"
& "$HOME\.agents\scripts\sync-usage.ps1" -Device Laptop-HP -Quiet
```

### Sinkronisasi di Perangkat Baru
```powershell
git clone <URL_REPO_GITHUB> "$HOME\.agents"
& "$HOME\.agents\scripts\install-external.ps1"
```

Jika folder `$HOME\.agents` sudah ada sebelumnya:
```powershell
cd "$HOME\.agents"
git init
git remote add origin <URL_REPO_GITHUB>
git fetch origin
git checkout -f main
& "$HOME\.agents\scripts\install-external.ps1"
```
