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

   int settlementImageDef1 = rmCreateObjectDef("image settlement 1");
   rmAddObjectDefItem(settlementImageDef1, "Settlement", 1, 0.0);
   rmPlaceObjectDefAtLoc(settlementImageDef1, 0, 0.072, 0.621, 1);

   int settlementImageDef2 = rmCreateObjectDef("image settlement 2");
   rmAddObjectDefItem(settlementImageDef2, "Settlement", 1, 0.0);
   rmPlaceObjectDefAtLoc(settlementImageDef2, 0, 0.960, 0.621, 1);

   int settlementImageDef3 = rmCreateObjectDef("image settlement 3");
   rmAddObjectDefItem(settlementImageDef3, "Settlement", 1, 0.0);
   rmPlaceObjectDefAtLoc(settlementImageDef3, 0, 0.682, 0.571, 1);

   int settlementImageDef4 = rmCreateObjectDef("image settlement 4");
   rmAddObjectDefItem(settlementImageDef4, "Settlement", 1, 0.0);
   rmPlaceObjectDefAtLoc(settlementImageDef4, 0, 0.332, 0.621, 1);

   rmSetStatusText("", 1.0);
}
