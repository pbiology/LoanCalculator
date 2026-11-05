IMAGE ?= loancalculator
NAME  ?= loancalculator
PORT  ?= 7070
DATA  ?= $(CURDIR)/data

.DEFAULT_GOAL := help
.PHONY: help build run up stop restart logs clean

help: ## Show this help
	@echo "Usage: make <target> [PORT=$(PORT)] [DATA=$(DATA)]"
	@echo
	@grep -E '^[a-zA-Z_-]+:.*## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*## "} {printf "  %-10s %s\n", $$1, $$2}'

build: ## Build the image
	docker build -t $(IMAGE) .

run: build ## Run in the foreground (Ctrl+C to stop)
	mkdir -p $(DATA)
	docker run --rm --name $(NAME) -p $(PORT):8000 -v $(DATA):/data $(IMAGE)

up: build ## Run in the background
	mkdir -p $(DATA)
	docker run -d --rm --name $(NAME) -p $(PORT):8000 -v $(DATA):/data $(IMAGE)
	@echo "Open http://localhost:$(PORT)"

stop: ## Stop the background container
	-docker stop $(NAME)

restart: stop up ## Rebuild and restart

logs: ## Follow container logs
	docker logs -f $(NAME)

clean: stop ## Stop and remove the image
	-docker rmi $(IMAGE)
