.method public final declared-synchronized report(Ljava/lang/String;)Ljava/lang/String;
    .registers 5
    monitor-enter v3
    :try_start
    invoke-direct {v3, v4}, Lcom/retq/solitairebot/control/RoundDiagnostics;->reportCurrent(Ljava/lang/String;)Ljava/lang/String;
    move-result-object v0
    sget-object v1, Lcom/retq/solitairebot/control/RoundDiagnostics;->previousRoundReport:Ljava/lang/String;
    if-eqz v1, :done
    new-instance v2, Ljava/lang/StringBuilder;
    invoke-direct {v2}, Ljava/lang/StringBuilder;-><init>()V
    const-string v1, "PREVIOUS ROUND (retained until next completed round):\n"
    invoke-virtual {v2, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    sget-object v1, Lcom/retq/solitairebot/control/RoundDiagnostics;->previousRoundReport:Ljava/lang/String;
    invoke-virtual {v2, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    const-string v1, "\n\nCURRENT ROUND:\n"
    invoke-virtual {v2, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    invoke-virtual {v2, v0}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    invoke-virtual {v2}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;
    move-result-object v0
    :done
    :try_end
    monitor-exit v3
    return-object v0
    :catchall
    move-exception v0
    monitor-exit v3
    throw v0
    .catchall {:try_start .. :try_end} :catchall
.end method
