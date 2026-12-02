.method public final recognizeAutomaticExposed(Landroid/graphics/Bitmap;IIIII)Lkotlin/Pair;
    .registers 15
    const-string v0, "bitmap"
    invoke-static {v9, v0}, Lkotlin/jvm/internal/Intrinsics;->checkNotNullParameter(Ljava/lang/Object;Ljava/lang/String;)V
    invoke-direct {v8}, Lcom/retq/solitairebot/vision/GlyphTemplates;->getAutomatic()Lcom/retq/solitairebot/vision/BundledCardRecognizer;
    move-result-object v1
    move-object v2, v9
    move v3, v10
    move v4, v11
    move v5, v12
    move v6, v13
    move v7, v14
    invoke-virtual/range {v1 .. v7}, Lcom/retq/solitairebot/vision/BundledCardRecognizer;->recognizeExposed(Landroid/graphics/Bitmap;IIIII)Lkotlin/Pair;
    move-result-object v0
    return-object v0
.end method
