# Standalone KiCad 10 CLI verification & export targets
KICAD_CLI ?= env -u APPDIR -u APPIMAGE -u LD_LIBRARY_PATH -u OWD kicad-cli
SCH := deliverables/ceiling_presence_sensor_v4_1.kicad_sch
PCB := deliverables/ceiling_presence_sensor_v4_1.kicad_pcb
OUT_DIR := build

.PHONY: verify erc drc pdf step clean

verify: erc drc

$(OUT_DIR):
	@mkdir -p $(OUT_DIR)

erc: $(OUT_DIR)
	$(KICAD_CLI) sch erc --format json --exit-code-violations --severity-error -o $(OUT_DIR)/v4_1_erc.json $(SCH)

drc: $(OUT_DIR)
	$(KICAD_CLI) pcb drc --format json --exit-code-violations --severity-error -o $(OUT_DIR)/v4_1_drc.json $(PCB)

pdf:
	$(KICAD_CLI) sch export pdf -o deliverables/ceiling_presence_sensor_v4_1_schematic.pdf $(SCH)

step:
	$(KICAD_CLI) pcb export step --subst-models -o deliverables/board.step $(PCB)

clean:
	rm -rf $(OUT_DIR)
