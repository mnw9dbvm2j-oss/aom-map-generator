void main(void)
{
   rmSetStatusText("", 0.01);
   rmSetMapSize(240, 240);
   rmTerrainInitialize("GrassA");

   rmPlacePlayersCircular(0.35, 0.35, 0.0);
   rmBuildAllAreas();

   int startingSettlementID = rmCreateObjectDef("starting settlement");
   rmAddObjectDefItem(startingSettlementID, "Settlement Level 1", 1, 0.0);
   rmSetObjectDefMinDistance(startingSettlementID, 0.0);
   rmSetObjectDefMaxDistance(startingSettlementID, 0.0);
   rmPlaceObjectDefPerPlayer(startingSettlementID, true);

   int closeGoldID = rmCreateObjectDef("close gold");
   rmAddObjectDefItem(closeGoldID, "gold mine", 1, 1.0);
   rmSetObjectDefMinDistance(closeGoldID, 16.0);
   rmSetObjectDefMaxDistance(closeGoldID, 26.0);
   rmPlaceObjectDefPerPlayer(closeGoldID, true, 1);

   int closeFoodID = rmCreateObjectDef("close food");
   rmAddObjectDefItem(closeFoodID, "chicken", 6, 4.0);
   rmSetObjectDefMinDistance(closeFoodID, 10.0);
   rmSetObjectDefMaxDistance(closeFoodID, 20.0);
   rmPlaceObjectDefPerPlayer(closeFoodID, true, 1);

   int closeTreeID = rmCreateObjectDef("close trees");
   rmAddObjectDefItem(closeTreeID, "oak tree", 1, 0.0);
   rmSetObjectDefMinDistance(closeTreeID, 8.0);
   rmSetObjectDefMaxDistance(closeTreeID, 18.0);
   rmPlaceObjectDefPerPlayer(closeTreeID, false, 8);

   int extraGoldID = rmCreateObjectDef("extra gold");
   rmAddObjectDefItem(extraGoldID, "gold mine", 1, 1.0);
   rmSetObjectDefMinDistance(extraGoldID, 38.0);
   rmSetObjectDefMaxDistance(extraGoldID, 55.0);
   rmPlaceObjectDefPerPlayer(extraGoldID, false, 1);

   int extraSettlementID = rmCreateObjectDef("extra settlement");
   rmAddObjectDefItem(extraSettlementID, "Settlement", 1, 0.0);
   rmSetObjectDefMinDistance(extraSettlementID, 34.0);
   rmSetObjectDefMaxDistance(extraSettlementID, 50.0);
   rmPlaceObjectDefPerPlayer(extraSettlementID, false, 1);

   int centerGoldID = rmCreateObjectDef("center gold");
   rmAddObjectDefItem(centerGoldID, "gold mine", 1, 1.0);
   rmPlaceObjectDefAtLoc(centerGoldID, 0, 0.50, 0.50, 1);

   int centerRelicID = rmCreateObjectDef("center relic");
   rmAddObjectDefItem(centerRelicID, "relic", 1, 0.0);
   rmPlaceObjectDefAtLoc(centerRelicID, 0, 0.50, 0.55, 1);

   rmSetStatusText("", 1.0);
}
