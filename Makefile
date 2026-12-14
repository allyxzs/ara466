.PHONY: test demo serve grafico check

test:
	python3 -m unittest discover -s tests -v

demo:
	./bin/ara466 demo

serve:
	./bin/ara466 serve

grafico:
	./bin/ara466 grafico

check: test demo
