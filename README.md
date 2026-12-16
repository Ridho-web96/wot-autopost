# WOT autopost (gratis)
Alur: brief (xlsx) -> queue/queue.csv -> render PNG/MP4 (Chrome headless + ffmpeg) -> manusia set approved=Y -> GitHub Actions tiap jam -> tools/ig_publish.py -> Instagram.
Perintah: build_queue.py | render.py content/NNN.json [--reel] | make_reel.py N | lint.py | ig_publish.py (dry-run kecuali PUBLISH=1) | export_tiktok.py
Panduan setup lengkap: lihat dokumen "Setup gratis: auto posting WOT".
