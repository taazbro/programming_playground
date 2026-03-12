.PHONY: check check-full

check:
	bash scripts/run-checks.sh

check-full:
	CHECK_NETWORK=1 CHECK_GUI=1 bash scripts/run-checks.sh --full
