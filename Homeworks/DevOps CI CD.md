### Домашнее задание к занятию «Что такое DevOps. СI/СD»

---

### Задание 1

**Что нужно сделать:**

1. Установите себе jenkins по инструкции из лекции или любым другим способом из официальной документации. Использовать Docker в этом задании нежелательно.
2. Установите на машину с jenkins [golang](https://golang.org/doc/install).
3. Используя свой аккаунт на GitHub, сделайте себе форк [репозитория](https://gitverse.ru/netology/svirt-cicd-materials). В этом же репозитории находится [дополнительный материал для выполнения ДЗ](https://gitverse.ru/netology/svirt-cicd-materials/content/main/CICD/8.2-hw.md).
4. Создайте в jenkins Freestyle Project, подключите получившийся репозиторий к нему и произведите запуск тестов и сборку проекта `go test .` и `docker build .`.

В качестве ответа пришлите скриншоты с настройками проекта и результатами выполнения сборки.
![Скриншот|675](../DevOps_Lectures/Pictures/Pasted%20image%2020261230183905.png)

![Скриншот|645](../DevOps_Lectures/Pictures/Pasted%20image%2020261230184006.png)
![Скриншот|602](../DevOps_Lectures/Pictures/Pasted%20image%2020261230184036.png)

---
### Задание 2

**Что нужно сделать:**

1. Создайте новый проект pipeline.
2. Перепишите сборку из задания 1 на declarative в виде кода.

В качестве ответа пришлите скриншоты с настройками проекта и результатами выполнения сборки.
![Скриншот|617](../DevOps_Lectures/Pictures/Pasted%20image%2020261231130056.png)
![Скриншот|575](../DevOps_Lectures/Pictures/Pasted%20image%2020261231130535.png)

---

### Задание 3

**Что нужно сделать:**

1. Установите на машину Nexus.
2. Создайте raw-hosted репозиторий.
3. Измените pipeline так, чтобы вместо Docker-образа собирался бинарный go-файл. Команду можно скопировать из Dockerfile.
4. Загрузите файл в репозиторий с помощью jenkins.

В качестве ответа пришлите скриншоты с настройками проекта и результатами выполнения сборки.
![Скриншот|630](../DevOps_Lectures/Pictures/Pasted%20image%2020261231131745.png)
![Скриншот|631](../DevOps_Lectures/Pictures/Pasted%20image%2020261231131815.png)
![Скриншот](../DevOps_Lectures/Pictures/Pasted%20image%2020261231132041.png)
pipeline {
    agent any
    stages {
        stage('Git') {
            steps {
                git branch: 'main', url: 'https://github.com/egordaronko-alt/sdvps-materials.git'
            }
        }
        stage('Test') {
            steps {
                sh '/usr/local/go/bin/go test .'
            }
        }
        stage('Build') {
            steps {
                sh '''
                    export PATH=$PATH:/usr/local/go/bin
                    CGO_ENABLED=0 GOOS=linux go build -a -installsuffix nocgo -o myapp .
                '''
            }
        }
        stage('Upload') {
            steps {
                sh 'curl -u admin:11111111 --upload-file myapp http://127.0.0.1:8081/repository/my-repo_n1/myapp'
            }
        }
    }
}

---

## Дополнительные задания* (со звёздочкой)

Их выполнение необязательное и не влияет на получение зачёта по домашнему заданию. Можете их решить, если хотите лучше разобраться в материале.

---

### Задание 4*

Придумайте способ версионировать приложение, чтобы каждый следующий запуск сборки присваивал имени файла новую версию. Таким образом, в репозитории Nexus будет храниться история релизов.

Подсказка: используйте переменную BUILD_NUMBER.

В качестве ответа пришлите скриншоты с настройками проекта и результатами выполнения сборки.

![Скриншот|597](../DevOps_Lectures/Pictures/Pasted%20image%2020261231132319.png)
Была изменен лишь stage('Upload')
        stage('Upload') {
            steps {
                sh 'curl -u admin:11111111 --upload-file myapp http://127.0.0.1:8081/repository/my-repo_n1/myapp-v${BUILD_NUMBER}'
            }