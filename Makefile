IMAGE ?= loancalculator
NAME  ?= loancalculator
PORT  ?= 7070

.DEFAULT_GOAL := help
.PHONY: help build run up stop restart logs clean

help: ## Show this help
	@echo "Usage: make <target> [PORT=$(PORT)]"
	@echo
	@grep -E '^[a-zA-Z_-]+:.*## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*## "} {printf "  %-10s %s\n", $$1, $$2}'

build: ## Build the image
	docker build -t $(IMAGE) .

run: build ## Run in the foreground (Ctrl+C to stop)
	docker run --rm --name $(NAME) -p $(PORT):80 $(IMAGE)

up: build ## Run in the background
	docker run -d --rm --name $(NAME) -p $(PORT):80 $(IMAGE)
	@echo "Open http://localhost:$(PORT)"

stop: ## Stop the background container
	-docker stop $(NAME)

restart: stop up ## Rebuild and restart

logs: ## Follow container logs
	docker logs -f $(NAME)

clean: stop ## Stop and remove the image
	-docker rmi $(IMAGE)
