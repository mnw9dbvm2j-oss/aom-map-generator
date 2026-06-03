// AoM MapForge sample output
// Run the program to generate a full map from image notes.

void main(void)
{
   rmSetStatusText("AoM MapForge sample", 0.01);
   rmSetMapSize(260, 260);
   rmTerrainInitialize("GrassA", 0.0);
   rmSetPlayerLocation(1, 0.200, 0.500);
   rmSetPlayerLocation(2, 0.800, 0.500);
   rmSetStatusText("AoM MapForge sample complete", 1.0);
}
