.PHONY: sync check test lint export restore-check install-units

sync:                 ## tarik T3 + t3-workflow ke vault
	python3 tools/sync_t3.py --vault .

check:                ## periksa wikilink rusak, nama ganda, frontmatter
	python3 tools/check_vault.py --vault .

test:                 ## uji exporter, checker, watcher, CLI dan API
	python3 -m unittest discover -s tests -v

lint:                 ## pastikan semua skrip Python bisa dikompilasi
	python3 -m py_compile tools/*.py bin/brain tests/*.py

export:               ## arsip portabel untuk mesin lain
	mkdir -p exports
	tar czf "exports/brain-$$(date +%Y%m%d-%H%M).tgz" \
		--exclude .git --exclude exports --exclude .brain.lock \
		--exclude __pycache__ --exclude '*.pyc' .
	@ls -lh exports | tail -1

restore-check:        ## clone the remote and validate the clone
	@REMOTE=$$(git remote get-url origin 2>/dev/null) || { \
		echo "tidak ada remote origin; restore-check butuh clone dari remote"; exit 2; }; \
	DEST=$$(mktemp -d); \
	trap 'rm -rf "$$DEST"' EXIT; \
	git clone -q "$$REMOTE" "$$DEST/brain"; \
	python3 "$$DEST/brain/tools/check_vault.py" --vault "$$DEST/brain" | tail -2

install-units:        ## pasang unit systemd user dari systemd/ lalu daemon-reload
	install -Dm644 systemd/brain-sync.service "$(HOME)/.config/systemd/user/brain-sync.service"
	install -Dm644 systemd/brain-sync.timer "$(HOME)/.config/systemd/user/brain-sync.timer"
	systemctl --user daemon-reload
	@systemctl --user enable --now brain-sync.timer
	@systemctl --user list-timers brain-sync.timer --no-pager
