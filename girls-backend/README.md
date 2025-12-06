## deploy
1. just upload src, it compile automatically
2. If DB schema changes, you need to delete `resources/escort.db`, then restart server `pm2 restart 0`