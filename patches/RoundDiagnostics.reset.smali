.method public final declared-synchronized reset(Ljava/lang/String;)V
    .registers 4
    :L0000
    monitor-enter v2
    :L0001
    sget-object v0, Lcom/retq/solitairebot/control/RoundDiagnostics;->items:Ljava/util/ArrayDeque;
    invoke-virtual {v0}, Ljava/util/ArrayDeque;->size()I
    move-result v0
    const/4 v1, 1
    if-le v0, v1, :overlap_clear
    const-string v0, ""
    invoke-direct {v2, v0}, Lcom/retq/solitairebot/control/RoundDiagnostics;->reportCurrent(Ljava/lang/String;)Ljava/lang/String;
    move-result-object v0
    sput-object v0, Lcom/retq/solitairebot/control/RoundDiagnostics;->previousRoundReport:Ljava/lang/String;
    :overlap_clear
    sget-object v0, Lcom/retq/solitairebot/control/RoundDiagnostics;->items:Ljava/util/ArrayDeque;
    :L0003
    invoke-virtual {v0}, Ljava/util/ArrayDeque;->clear()V
    :L0006
    sget-object v0, Lcom/retq/solitairebot/control/RoundDiagnostics;->counts:Ljava/util/LinkedHashMap;
    :L0008
    invoke-virtual {v0}, Ljava/util/LinkedHashMap;->clear()V
    :L000b
    sget-object v0, Lcom/retq/solitairebot/control/RoundDiagnostics;->timings:Ljava/util/LinkedHashMap;
    :L000d
    invoke-virtual {v0}, Ljava/util/LinkedHashMap;->clear()V
    :L0010
    invoke-static {}, Ljava/lang/System;->nanoTime()J
    :L0013
    move-result-wide v0
    :L0014
    sput-wide v0, Lcom/retq/solitairebot/control/RoundDiagnostics;->startMs:J
    :L0016
    if-eqz v3, :L0020
    :L0018
    const/16 v0, 36
    :L001a
    invoke-static {v3, v0}, Lkotlin/text/StringsKt;->take(Ljava/lang/String;I)Ljava/lang/String;
    :L001d
    move-result-object v0
    :L001e
    if-nez v0, :L0022
    :L0020
    const-string v0, "unspecified"
    :L0022
    sput-object v0, Lcom/retq/solitairebot/control/RoundDiagnostics;->round:Ljava/lang/String;
    :L0024
    const-string v0, "ROUND"
    :L0026
    const-string v1, "session reset"
    :L0028
    invoke-virtual {v2, v0, v1}, Lcom/retq/solitairebot/control/RoundDiagnostics;->record(Ljava/lang/String;Ljava/lang/String;)V
    :L002b
    monitor-exit v2
    :L002c
    return-void
    :L002d
    move-exception v3
    :L002e
    monitor-exit v2
    :L002f
    throw v3
    :L0030
    .catchall {:L0001 .. :L002b} :L002d
    .catchall {:L002e .. :L002f} :L002d
.end method
