.PHONY: sync check test export

sync:                 ## tarik T3 + t3-workflow ke vault
	python3 tools/sync_t3.py --vault .

check:                ## periksa wikilink rusak, nama ganda, frontmatter
	python3 tools/check_vault.py --vault .

test:                 ## uji exporter + checker
	python3 -m unittest discover -s tests -v

export:               ## arsip portabel untuk mesin lain
	mkdir -p exports
	tar czf "exports/brain-$$(date +%Y%m%d-%H%M).tgz" --exclude .git --exclude exports .
	@ls -lh exports | tail -1

restore-check:        ## clone the remote and validate the clone
	@DEST=$$(mktemp -d); \
	git clone -q "$$(git remote get-url origin)" "$$DEST/brain"; \
	python3 "$$DEST/brain/tools/check_vault.py" --vault "$$DEST/brain" | tail -2; \
	rm -rf "$$DEST"
