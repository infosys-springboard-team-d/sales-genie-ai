COMPOSE ?= docker compose

.DEFAULT_GOAL := help
.PHONY: help check-env build up rebuild-up down restart ps logs migrate test

help:
	@printf "SalesGenie development commands:\n"
	@printf "  make build    Build frontend and backend images\n"
	@printf "  make up       Start the full stack (builds missing images)\n"
	@printf "  make rebuild-up  Rebuild images and start the full stack\n"
	@printf "  make down     Stop the stack (keeps database volume)\n"
	@printf "  make restart  Restart all services\n"
	@printf "  make ps       Show service status\n"
	@printf "  make logs     Follow service logs\n"
	@printf "  make migrate  Apply database migrations\n"
	@printf "  make test     Run the Python test suite locally\n"

check-env:
	@test -f .env || { echo "Missing .env; copy .env.example to .env and set POSTGRES_PASSWORD."; exit 1; }

build: check-env
	$(COMPOSE) build

up: check-env
	$(COMPOSE) up -d

rebuild-up: check-env
	$(COMPOSE) up --build -d

down:
	$(COMPOSE) down

restart: check-env
	$(COMPOSE) restart

ps:
	$(COMPOSE) ps

logs:
	$(COMPOSE) logs --follow --tail=100

migrate: check-env
	$(COMPOSE) exec backend python -m alembic upgrade head

test:
	python -m pytest db/tests -q
