// Faber Parts — Clip de câbles pour bord de bureau, paramétrique
// Desk-edge cable clip, parametric. Licence CC BY 4.0.
// Imprimé couché sur le flanc : profil 2D extrudé, aucun support.

/* [Bureau / Desk] */
desk_thickness = 25;   // épaisseur du plateau (mm)
clearance      = 0.2;  // jeu ajouté à l'épaisseur
grip           = 0.6;  // hauteur des bosses de serrage (de chaque côté)
arm_length     = 22;   // profondeur de prise sur le plateau

/* [Câbles / Cables] */
cable_bundle   = 10;   // diamètre intérieur du passe-câbles
opening_ratio  = 0.6;  // ouverture d'insertion = ratio × diamètre

/* [Pièce / Part] */
wall           = 3;    // épaisseur des parois
width          = 15;   // largeur de la pièce (= hauteur d'impression)

$fn = 96;

gap  = desk_thickness + clearance;
H    = gap + 2*wall;
R_in = cable_bundle/2;
R_out= R_in + wall;
open_w = opening_ratio * cable_bundle;

module clamp2d() {
  difference() {
    square([arm_length + wall, H]);
    translate([wall, wall]) square([arm_length + 1, gap]);
  }
  // bosses de serrage près de l'extrémité des bras
  for (y = [wall, wall + gap])
    translate([wall + arm_length - 4, y]) scale([2, 1]) circle(r = grip, $fn = 48);
  // arrondi d'entrée
}

module ring2d() {
  cx = wall + R_out;          // anneau sous le dos du clip
  cy = -R_in;
  difference() {
    union() {
      translate([cx, cy]) circle(r = R_out);
      translate([0, cy]) square([cx, -cy + 0.01]);
      square([cx + R_out, 0.01]);
    }
    translate([cx, cy]) circle(r = R_in);
    // fente d'insertion orientée vers le bas-avant
    translate([cx, cy]) rotate(-45) translate([0, -open_w/2]) square([R_out + 1, open_w]);
  }
}

linear_extrude(height = width) union() { clamp2d(); ring2d(); }
