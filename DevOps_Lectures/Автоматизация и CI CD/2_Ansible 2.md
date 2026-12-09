1.  Введение
2.  YAML. Playbook. Role
3.  Практика. Пишем плейбуки
4.  Ansible roles
5.  Практика. Работа с ролями Ansible
6.  Ansible. Расширенные возможности
7.  Практика. Переменные и теги в Ansible
8.  Итоги
9.  Домашнее задание
---
# Пример плейбука
В примере плейбук состоит из двух разделов, для каждого отдельно выбираются целевые хосты и запускаются роли или задачи:
```yaml
---
- name: Playbook 1 name
  hosts: group1
  roles:
    - role1
- name: Playbook 2 name
  hosts: group2,group3
  tasks:
    - name: task 1 in playbook 2
      debug:
        msg: "Hello World"
    - name: task 2 in playbook 2
      service:
        name: sshd
        state: restarted
```
# Vagrant provision
При создании ВМ с помощью Vagrant может понадобиться производить донастройку ВМ. Vagrant позволяет делать это с помощью provision. Можно использовать shell или ansible.
**Пример:**
```yaml
Vagrant.configure("2") do |config|
  config.vm.provision "ansible" do |ansible|
    ansible.playbook = "playbook.yml"
  end
end
```