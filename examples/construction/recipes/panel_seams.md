# panel_seams: plate lines, joints and hatches with `seam`

**Reach for it when** two plates, boards or stones meet flush: hull panels, armour, hatches, housings, lids, planks, ashlar.

**Idea.** A `seam` shape never adds or removes a part. It cuts a groove where its surface crosses the body. So draw the *plate* as a box or group, not the line.

The spec (`panel_seams.json`) is an armour block that uses each trick once:
- `edge_line`: a mirrored group of two boxes gives a stepped plate line on both ends, over the bevels and round the back.
- `frame`: one box, half sunk in the face, outlines a panel on the front only.
- `cols` and `rows`: one box repeated with gaps as wide as itself draws evenly spaced lines; two such shapes make a grid. They are exactly as high and as wide as `frame`, so their ends fall on its line.
- `hatch`: a cylinder whose end is inside the block gives a round hatch line; a smaller polygon inside it gives a bolt or key socket.

**Numbers to change:** `blend` is the depth (0.5 to 1.5% of the asset's size); keep one value for main lines and about half of it for minor ones.

**Linked values:** in a grid, `steps` = 2 x the box's width.

**What goes wrong**
- Blend 0: no line at all.
- A cutter as wide as the body puts its surface on the body's surface and rounds the edges: make it clearly longer or clearly shorter.
- Lines closer together than about 4 x `blend` melt into each other.
- A seam acts only on what comes before it in its list and layer: add bolts and trim after it.
- To make a plate a different material or colour, raise it 1 cm as its own shape. A seam only marks the line.
