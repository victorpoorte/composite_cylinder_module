# Reproduction: Parnas et al. (2002)

This example reproduces the winding angle and thickness analysis presented in:

Levend Parnas and Nuran Katirci (2002). *Design of fiber-reinforced composite pressure vessels under various loading conditions.* Composite Structures Vol 58(1)
[https://doi.org/10.1016/S0263-8223(02)00037-5](https://doi.org/10.1016/S0263-8223(02)00037-5)

The goal is to validate the thick-walled composite model implementation by comparing results with published burst pressure predictions.

For reproduction settings, see the included `*.yaml` files and `main.py`.

## Note on Figure Differences
The burst pressure as a function of winding angle are not exactly the same as the ones observed in the cited paper. This is because burst pressure is dependent on the assumed values in the failure criterion, which are not all reported in the cited paper, leading to the differences.
