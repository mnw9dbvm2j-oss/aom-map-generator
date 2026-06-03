void main(void)
{
   rmSetStatusText("", 0.01);
   rmSetMapSize(200, 200);
   rmTerrainInitialize("GrassA");

   if (cNumberNonGaiaPlayers >= 1) rmSetPlayerLocation(1, 0.200, 0.380);
   if (cNumberNonGaiaPlayers >= 2) rmSetPlayerLocation(2, 0.800, 0.500);
   if (cNumberNonGaiaPlayers >= 3) rmSetPlayerLocation(3, 0.200, 0.620);

   rmBuildAllAreas();

   int startingSettlementID = rmCreateObjectDef("starting settlement");
   rmAddObjectDefItem(startingSettlementID, "Settlement Level 1", 1, 0.0);
   rmSetObjectDefMinDistance(startingSettlementID, 0.0);
   rmSetObjectDefMaxDistance(startingSettlementID, 0.0);
   rmPlaceObjectDefPerPlayer(startingSettlementID, true);

   int closeGoldID = rmCreateObjectDef("close gold");
   rmAddObjectDefItem(closeGoldID, "gold mine", 1, 1.0);
   rmSetObjectDefMinDistance(closeGoldID, 16.0);
   rmSetObjectDefMaxDistance(closeGoldID, 24.0);
   rmPlaceObjectDefPerPlayer(closeGoldID, true, 1);

   int closeTreeID = rmCreateObjectDef("close trees");
   rmAddObjectDefItem(closeTreeID, "oak tree", 1, 0.0);
   rmSetObjectDefMinDistance(closeTreeID, 8.0);
   rmSetObjectDefMaxDistance(closeTreeID, 16.0);
   rmPlaceObjectDefPerPlayer(closeTreeID, false, 6);

   int closeFoodID = rmCreateObjectDef("close food");
   rmAddObjectDefItem(closeFoodID, "goat", 2, 2.0);
   rmSetObjectDefMinDistance(closeFoodID, 10.0);
   rmSetObjectDefMaxDistance(closeFoodID, 18.0);
   rmPlaceObjectDefPerPlayer(closeFoodID, true, 1);

   int extraSettlementID = rmCreateObjectDef("extra settlement");
   rmAddObjectDefItem(extraSettlementID, "Settlement", 1, 0.0);
   rmSetObjectDefMinDistance(extraSettlementID, 32.0);
   rmSetObjectDefMaxDistance(extraSettlementID, 45.0);
   rmPlaceObjectDefPerPlayer(extraSettlementID, false, 1);

   rmSetStatusText("", 1.0);
}
