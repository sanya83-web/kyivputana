## deployment
1. upload src
2. `pm2 restart 1`
    сборка идет долго, скорее всего из-за этого bad gateway
4. check ~/.pm2/logs/girls-frontend-out.log там процесс сборки можно проследить (до `Listening on http://0.0.0.0:8081`)