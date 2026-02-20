COMPOSE = docker-compose
SERVICE = dropbot

help:
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-12s\033[0m %s\n", $$1, $$2}'

build:
	$(COMPOSE) build

up:
	$(COMPOSE) up -d

down:
	$(COMPOSE) down

restart:
	$(COMPOSE) restart

logs:
	$(COMPOSE) logs -f

shell:
	docker exec -it $(SERVICE) /bin/bash

rebuild:
	$(COMPOSE) down
	$(COMPOSE) build
	$(COMPOSE) up -d
	$(COMPOSE) logs -f

status:
	docker ps --filter name=$(SERVICE)

data:
	ls -lh data/

clean:
	$(COMPOSE) down --rmi local --volumes

.PHONY: build up down restart logs shell clean help