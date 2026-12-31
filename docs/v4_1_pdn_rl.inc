* Auto-generated FastHenry2 PDN SPICE subcircuits
* FastHenry2 extracted PDN parasitics for V5_SYS (R_dc=13.47 mOhm, R@10MHz=14.15 mOhm, L@10MHz=11.67 nH)
.subckt pdn_v5_sys p_in p_out
R_dc p_in p_mid 0.013473
L_hf p_mid p_out 11.6740n
R_skin p_mid p_out 0.010000
.ends pdn_v5_sys

* FastHenry2 extracted PDN parasitics for V3V3 (R_dc=29.21 mOhm, R@10MHz=30.67 mOhm, L@10MHz=11.08 nH)
.subckt pdn_v3v3 p_in p_out
R_dc p_in p_mid 0.029211
L_hf p_mid p_out 11.0755n
R_skin p_mid p_out 0.010000
.ends pdn_v3v3

