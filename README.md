# Лабораторная работа Л10: Дополнительные инструменты для Kubernetes (Helm, Kompose, Kustomize)

## 1. Цель работы
Изучение дополнительных инструментов для работы с Kubernetes (`Helm`, `Kompose`, `Kustomize`). Преобразование Docker Compose проекта мониторинга (`prometheus-grafana`) в Helm-чарт, установка релиза и обновление его параметров, а также развёртывание двух параллельных окружений (`dev` и `prod`) для приложения `flask-redis` с использованием `Kustomize` и переменных окружения

---

## 2. Подготовка окружения и установка Helm и Kompose
Кластер `minikube` очищен от ресурсов предыдущей работы, проверен IP виртуальной машины (`10.0.2.4`), установлены `Helm` и `Kompose` (`v1.34.0`)

```bash
kompose version
hostname -I
```

<img width="591" height="129" alt="image" src="https://github.com/user-attachments/assets/962b4621-6140-433a-97ef-5b98d402ff2f" />


---

## 3. Конвертация `prometheus-grafana` в Helm-чарт через Kompose
Подготовлена конфигурация `compose.yaml` со стеком `prometheus`, `grafana` и `blackbox`, после чего выполнена конвертация в Helm-чарт командой `kompose convert --chart`

```bash
kompose convert --chart
ls -la
```

<img width="883" height="401" alt="image" src="https://github.com/user-attachments/assets/61099719-fce4-430b-b5d0-d6875b76c40c" />


---

## 4. Доработка чарта `promgra`, установка релиза и проверка Grafana
Каталог переименован в `promgra`, в `Chart.yaml` задано имя `promgra`, настроен сервис `grafana` типа `LoadBalancer` с `externalIPs` (`10.0.2.4`) и вынесены параметры в `values.yaml` (`EXTERNAL_IP`, `EXTERNAL_PORT`, `GF_ADMIN_PASSWORD`). Проверка `helm lint promgra` прошла без ошибок, чарт упакован через `helm package`, запущен туннель `minikube tunnel --bind-address 10.0.2.4`, выполнен `helm install promgra`, а затем `helm upgrade` с изменением порта на `3456`

```bash
helm lint promgra
helm package promgra
helm install promgra ./promgra-*.tgz
helm upgrade promgra ./promgra --set EXTERNAL_PORT=3456
kubectl get services
```

<img width="1147" height="377" alt="image" src="https://github.com/user-attachments/assets/7f18ff2e-b0c9-405e-b2dd-f31c3708cff7" />


<img width="801" height="223" alt="image" src="https://github.com/user-attachments/assets/9b5dd5c8-04ff-4588-baa3-332cd1a2fe09" />


---

## 5. Подготовка базовых манифестов и оверлеев `dev` и `prod` в Kustomize
Приложение `flask_redis` вынесено в базовый каталог с чтением переменных окружения `REDIS_HOST` и `ENV`, собран образ `flask:v2` в `minikube`, описаны `base` и оверлеи `dev` (порт `54321`, `2` реплики, `REDIS_HOST=dev-redis`, `ENV=DEVELOPMENT`) и `prod` (порт `12345`, `3` реплики, `REDIS_HOST=prod-redis`, `ENV=PRODUCTION`). После согласования порта приложения (`5000` в `Dockerfile`) с `targetPort` в манифестах оба окружения применены через `kubectl apply -k`

```bash
minikube image build -t flask:v2 base/flask_redis/
kubectl kustomize dev
kubectl kustomize prod
kubectl apply -k dev/
kubectl apply -k prod/
```

<img width="1021" height="535" alt="image" src="https://github.com/user-attachments/assets/841fe3e3-ec60-469b-a89e-7e85df1ed70b" />


<img width="791" height="225" alt="image" src="https://github.com/user-attachments/assets/47fd5eb0-f2c3-4a7a-86ae-61401de96080" />


---

## 6. Проверка работы `dev` и `prod` окружений
Запросы `curl` к сервисам обоих окружений (`http://10.0.2.4:54321` и `http://10.0.2.4:12345`) вернули корректные ответы от разных подов (`dev-flask-app-...` и `prod-flask-app-...`) с независимыми счётчиками посещений и значениями `DEVELOPMENT` и `PRODUCTION`

```bash
curl http://10.0.2.4:54321
curl http://10.0.2.4:12345
```

<img width="865" height="114" alt="image" src="https://github.com/user-attachments/assets/8e59a3b7-b6c9-44a4-b92d-714ecee91949" />


---

## 7. Вывод
В ходе лабораторной работы освоен перевод Docker Compose проекта мониторинга (`prometheus-grafana`) в Helm-чарт с помощью `kompose`, выполнена установка и обновление параметров релиза в `minikube`, а также развёрнуты изолированные окружения `dev` и `prod` для приложения `flask-redis` с помощью `Kustomize` и проброса переменных окружения
