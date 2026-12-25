# Домашнее задание к занятию «Kubernetes. Часть 1»

Это задание для самостоятельной отработки навыков и не предполагает обратной связи от преподавателя. Его выполнение не влияет на завершение модуля. Но мы рекомендуем его выполнить, чтобы закрепить полученные знания.

### Задание 1

**Выполните действия:**

1. Запустите Kubernetes локально, используя k3s или minikube на свой выбор.
2. Добейтесь стабильной работы всех системных контейнеров.
![Скриншот](../DevOps_lectures/Pictures/Pasted%20image%2020261203200130.png)

### Задание 2

Есть файл с деплоем:

```
apiVersion: apps/v1
kind: Deployment
metadata:
  name: redis
spec:
  selector:
    matchLabels:
      app: redis
  replicas: 1
  template:
    metadata:
      labels:
        app: redis
    spec:
      containers:
      - name: master
        image: bitnami/redis
        env:
         - name: REDIS_PASSWORD
           value: password123
        ports:
        - containerPort: 6379
```
**Выполните действия:**

1. Измените файл с учётом условий:

 * redis должен запускаться без пароля;
 * создайте Service, который будет направлять трафик на этот Deployment;
 * версия образа redis должна быть зафиксирована на 6.0.13.

2. Запустите Deployment в своём кластере и добейтесь его стабильной работы.

![Скриншот](../DevOps_lectures/Pictures/Pasted%20image%2020261203201802.png)
![Скриншот](../DevOps_lectures/Pictures/Pasted%20image%2020261203201820.png)


### Задание 3

**Выполните действия:**

1. Напишите команды kubectl для контейнера из предыдущего задания:

 - выполнения команды ps aux внутри контейнера;
kubectl exec redis-7fb6c8c58-x9gv2 -- ps aux
 - просмотра логов контейнера за последние 5 минут;
kubectl logs redis-7fb6c8c58-x9gv2 --since=5m
 - удаления контейнера;
 kubectl delete pod redis-7fb6c8c58-x9gv2
 - проброса порта локальной машины в контейнер для отладки.
kubectl port-forward redis-7fb6c8c58-wc9wm 6380:6379
### Задание 4

Есть конфигурация nginx:

```
location / {
    add_header Content-Type text/plain;
    return 200 'Hello from k8s';
}
```

**Выполните действия:**

Напишите yaml-файлы для развёртки nginx, в которых будут присутствовать:

 - ConfigMap с конфигом nginx;
 - Deployment, который бы подключал этот configmap;
 - Ingress, который будет направлять запросы по префиксу /test на наш сервис.
![Скриншот](../DevOps_lectures/Pictures/Pasted%20image%2020261203203608.png)
![Скриншот](../DevOps_lectures/Pictures/Pasted%20image%2020261203203651.png)