.PHONY: all certs run-server run-client run-client-config run-rogue clean

all: certs run-server run-client run-rogue

certs:
	@echo "Generating certificates..."
	./gen-certs.sh

run-server:
	@echo "Starting management server..."
	python3 management_server.py

run-client:
	@echo "Running trusted industrial device (hello)..."
	python3 industrial_device.py

run-client-config:
	@echo "Running trusted industrial device (set_config)..."
	python3 industrial_device.py config

run-rogue:
	@echo "Running rogue device (should fail)..."
	python3 rogue_device.py

clean:
	@echo "Removing generated certificates..."
	rm -rf certs/
