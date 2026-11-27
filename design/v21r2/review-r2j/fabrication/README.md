# Magnetide v21r2j fabrication pack

Open **Magnetide r2j - Fabrication Instructions.pdf** first. It includes the print list, a 1:1 flat drawing, a folded section, coupon instructions and first-article checks.

- **01 Print STL** contains five named STL files for six prints. Use millimetres, 100% scale and the supplied bed orientations. Print the cap file twice. The meshes were exported from the r2j assembly in Fusion and repositioned for printing.
- **02 Laser DXF** contains the L01 yoke cut profile, a separate bend-reference DXF and two test coupons. Use only files marked `CUT_ONLY` for laser CAM. L01 has one outside profile and eight Ø3.40 holes per blank. The same blank makes the two mirrored yokes. The reference DXF carries bend centres and upper-yoke terminal reservations on independent layers.
- **03 Folded STEP Reference** contains the two r2j yokes in their nominal folded state. The flat introduces eight local bend reliefs for shop review. The upper-only terminal holes in the STEP are design reservations pending feedthrough selection and a review of edge integrity.
- **Geometry Verification.json** lists the digital mesh and DXF checks and the SHA-256 hashes of the fabrication geometry.

The flat is nominal for 3.00 mm low-carbon magnetic steel, two 90° bends per side where a lug is present, inside radii R3.0 and R1.5, and K = 0.44 for each radius. Have the fabricator validate the two bend setups with the provided coupons and confirm kerf, stock, relief and usable tooling. If needed, use the included generator with the confirmed K values, for example `python Generate_Flat_After_Coupon.py out --k-wall 0.42 --k-lug 0.39`. The numbers in this example illustrate the syntax. Regenerate from the shop's values and confirm the folded dimensions on one first article.

Prototype parts require dry fitting, seal and feedthrough review, and a plain-water leak test with all power disconnected before proceeding to any laboratory-approved powered test.
