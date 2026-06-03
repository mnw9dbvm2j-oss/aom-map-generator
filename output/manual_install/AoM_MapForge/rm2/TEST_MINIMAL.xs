void main(void)
{
   rmSetStatusText("", 0.01);
   rmSetMapSize(200, 200);
   rmTerrainInitialize("GrassA");

   rmPlacePlayersCircular(0.35, 0.35, 0.0);
   rmBuildAllAreas();

   int startingSettlementID = rmCreateObjectDef("starting settlement");
   rmAddObjectDefItem(startingSettlementID, "Settlement Level 1", 1, 0.0);
   rmSetObjectDefMinDistance(startingSettlementID, 0.0);
   rmSetObjectDefMaxDistance(startingSettlementID, 0.0);
   rmPlaceObjectDefPerPlayer(startingSettlementID, true);

   rmSetStatusText("", 1.0);
}
