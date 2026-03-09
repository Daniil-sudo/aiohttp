


# Пример метода POST
```powershell
$body = '{"title":"phone","description":"new","owner":"Anna"}'                                                       
$response = Invoke-RestMethod -Uri http://localhost:5000/ads -Method POST -Body $body -ContentType "application/json"
$response
```

# Получение конкретного объявления по ID
```powershell 
$id = 1
$response = Invoke-RestMethod -Uri "http://localhost:5000/ads/$id" -Method GET
$response
```
# Обновление объявления по ID
```powershell
$id = 1
$body = '{"title":"phone updated","description":"updated description","owner":"Anna"}'
$response = Invoke-RestMethod -Uri "http://localhost:5000/ads/$id" -Method PUT -Body $body -ContentType "application/json"
$response
```
# Удаление объявления по ID
```powershell
$id = 1
$response = Invoke-RestMethod -Uri "http://localhost:5000/ads/$id" -Method DELETE
$response