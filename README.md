# TP1 · Virtualisation avec KVM/QEMU et libvirt

Master BD2C · FSAC · Module Virtualisation et Cloud Computing · 2026/2027
Étudiante : hafsamasrour

Ce compte rendu présente la création, le clonage, la capture d'image, la généralisation en template et le déploiement de VM avec KVM/QEMU/libvirt. Les sorties brutes sont dans `preuves/`, les captures d'écran dans `captures/`.

## 1. Poste hôte et parcours choisi

- Parcours : **Ubuntu 24.04 LTS** (un seul parcours, Rocky non utilisé).
- Hôte : Ubuntu 24.04 dans une VM **VirtualBox** (nom `Ubuntu-Exam-Propre`), 4 vCPU, 6 Go de RAM, disque de 50 Go, virtualisation imbriquée activée.
- Machine physique : Intel Core i5-10210U, 16 Go de RAM, Windows 11.
- Connexion libvirt : `qemu:///system`, réseau NAT `default`, firmware **BIOS** (grub-pc), disque et réseau VirtIO.
- Particularité : Hyper-V désactivé via une entrée de démarrage Windows dédiée (`hypervisorlaunchtype off`) pour que VirtualBox expose VT-x.

## 2. Diagnostic KVM/libvirt (Partie A)

- Processeur Intel, flag `vmx`, `Virtualization: VT-x`, modules `kvm_intel` et `kvm` chargés, `/dev/kvm` présent.
- `kvm-ok` : « KVM acceleration can be used ».
- Outils présents : virt-install, virt-clone, qemu-img, virt-sysprep, genisoimage.
- Preuves : `preuves/diagnostic-kvm.txt`, `preuves/validation-A.txt`.
- Note : `vmx` indique que l'extension est exposée à l'OS, pas à elle seule que KVM fonctionne. C'est `kvm-ok` qui le confirme.

## 3. Création et administration de la VM (Parties B)

- ISO : Ubuntu Server 24.04.3, somme de contrôle vérifiée (`preuves/iso-verification.txt` : OK).
- VM `ubuntu-vm01` : 2 vCPU, 2048 Mio, disque QCOW2 de 15 Gio VirtIO, NAT `default`, VNC limité à 127.0.0.1, canal agent invité.
- Installation avec 3072 Mio (voir difficultés), puis mémoire ramenée à 2048 Mio.
- Hostname `srv-source`, partitionnement simple ext4 sans LVM, OpenSSH installé.
- Administration : `dominfo`, `domblklist`, `domiflist`, `dumpxml`, `domifaddr --source agent`, test d'arrêt/redémarrage.
- Preuves : `preuves/dominfo.txt`, `domblklist.txt`, `domiflist.txt`, `source.xml`, `domifaddr-agent.txt`, `source-identites.txt`.

Réponses aux questions :
1. `shutdown` demande un arrêt propre à l'OS invité ; `destroy` coupe brutalement la VM.
2. `destroy` arrête la VM mais ne touche pas au fichier disque.
3. `undefine` supprime la définition libvirt, et conserve normalement les disques.
4. VirtIO fournit des pilotes paravirtualisés, plus performants que des périphériques émulés.
5. Le XML décrit le matériel, pas le contenu des disques : sans le fichier QCOW2, la VM ne peut pas être reconstituée.

Pourquoi le NAT permet l'accès Internet sans exposition : le NAT traduit l'adresse privée de la VM (192.168.122.x) vers celle de l'hôte pour les connexions sortantes. Aucune règle ne redirige les connexions entrantes non sollicitées vers la VM.

## 4. Clone complet et identités (Partie C)

| Élément | Source `ubuntu-vm01` | Clone `ubuntu-vm02` | Identique ? |
|---|---|---|---|
| UUID libvirt | 8a86a951-b284-4509-8f49-7fdcb4dcc6d7 | 87fee02a-8674-4cf0-893c-9076f586ff48 | différent |
| MAC | 52:54:00:47:48:14 | 52:54:00:74:3e:6f | différente |
| IP (04/11/2026) | 192.168.122.187 | 192.168.122.187 | identique (conflit) |
| Hostname | srv-source | srv-source | identique |
| machine-id | 8a86a951b28445098f497fdcb4dcc6d7 | 8a86a951b28445098f497fdcb4dcc6d7 | identique |
| Empreinte SSH ED25519 | SHA256:V3Ga30v78XBQVMia4uOLB2xHcmsUjSfAqLov1r17j9Y | idem | identique |
| `/opt/tp1/version.txt` | v1 | v1 | identique (contenu copié) |

- Le clone n'a pas de backing file (`preuves/clone-infos.txt`) : disque complet et indépendant.
- Indépendance prouvée : `clone.txt` créé dans le clone n'existe pas dans la source (« Disques independants : controle reussi »).
- Les deux VM démarrées ensemble ont obtenu la même IP : le DHCP les confond car le Client ID/DUID est dérivé du machine-id dupliqué (`preuves/dhcp-leases-clone.txt`, `preuves/ips-agent.txt`).

Explications :
- Nouvelle MAC mais même machine-id : `virt-clone` renouvelle les identifiants matériels virtuels (UUID, MAC), mais copie le disque tel quel avec les identités internes de l'OS.
- Risque des clés SSH hôte dupliquées : deux serveurs ont la même identité cryptographique, donc l'un peut se faire passer pour l'autre sans alerte côté client.
- Isoler un clone de production avant de le démarrer : il reprend les mêmes identités, accès et configurations réseau et peut perturber le service d'origine.
- Un clone complet n'est pas un template : il n'est ni généralisé ni prévu pour une personnalisation au premier démarrage.

## 5. Image d'OS et réimportation (Partie D)

Fiche de l'image `ubuntu-os-capture-v1.qcow2` :

- Système : Ubuntu 24.04.3 LTS Server, x86_64.
- Format : QCOW2, capacité virtuelle 15 GiB.
- Firmware : BIOS (grub-pc), disque VirtIO `vda`, réseau VirtIO sur NAT `default`.
- Logiciels : openssh-server, cloud-init, qemu-guest-agent. Donnée témoin : `/opt/tp1/version.txt`.
- Statut : **capture non généralisée**. Compte local `hafsa` (mot de passe de laboratoire, usage local uniquement).
- Somme de contrôle : voir `preuves/capture.sha256`.
- Réimportation : copie de travail par `qemu-img convert`, puis `virt-install --import` (VM `ubuntu-restore01`).

Preuves : `preuves/capture.sha256`, `capture-config.xml`, `restore-*.txt`, `restore.xml`, `restore-verification.txt`. Le système a démarré sans installation interactive et a retrouvé le fichier témoin.

Réponses : `--import` remplace l'installation car le disque contient déjà un système. Une capture est une image d'OS (partitions, système, logiciels), contrairement à un QCOW2 vide. Avec plusieurs disques, une NVRAM UEFI ou un TPM, il faudrait aussi conserver ces éléments. Lancer plusieurs copies non généralisées en production dupliquerait identités, clés et adresses.

## 6. Template généralisé (Partie E)

Fiche `ubuntu-template-v1.qcow2` :

- OS : Ubuntu 24.04.3 LTS, x86_64. Logiciels communs : cloud-init (datasource NoCloud), qemu-guest-agent, openssh-server.
- Matériel attendu : BIOS, VirtIO, réseau DHCP (Netplan `dhcp4` sur `enp1s0`, sans MAC imposée).
- Nettoyage : `cloud-init clean --logs --seed`, puis `virt-sysprep` sur une **copie** avec `machine-id,ssh-hostkeys,udev-persistent-net,logfiles,tmp-files,bash-history`.
- Comptes conservés : `hafsa` (mot de passe de laboratoire, usage local uniquement, pas de diffusion). Le template reste un artefact de laboratoire tant qu'il n'a pas été audité.
- Personnalisation attendue : cloud-init NoCloud (meta-data, user-data).
- SHA-256 : `e250d513acddfa644b57ad70b3f3d937549a8f2737ba6ef2829932e9cdf6cf33` (vérifié OK, `preuves/template.sha256`).
- Preuves : `preuves/template-*.txt`.

Le template n'est jamais utilisé comme disque inscriptible : chaque instance part d'une copie.

## 7. Déploiement de app01 et app02 (Partie F)

Chaque instance : copie du template, `virt-sysprep --enable customize`, ISO `cidata` (meta-data + user-data), `virt-install --import`. Clé SSH dédiée `tp1_kvm` ; seule la clé publique est injectée.

| Vérification | app01 | app02 | Résultat |
|---|---|---|---|
| UUID libvirt | 116caf7a-5d01-430c-aacb-a29b8f119cb9 | e1c747c0-0acf-48c9-a8ce-08709c5450b7 | différents |
| Disque | ubuntu-app01.qcow2 | ubuntu-app02.qcow2 | distincts, sans backing file |
| MAC | 52:54:00:0a:a5:6e | 52:54:00:e1:b6:57 | différentes |
| IP | 192.168.122.49 | 192.168.122.122 | pas de conflit |
| Hostname | app01 | app02 | conforme |
| machine-id | a9100b85e5218cd08b30c4fba5fd6fed | 772acb35f14cb6fd8c9ee6c5e86080e1 | différents, non vides |
| Empreinte SSH ED25519 | SHA256:T85DFE6RSjhFyIEkuojM9wlO1yQR3DToD3Njv4syC8o | SHA256:K0lGqLx5lHTxQAaQcyb5cC4ri4v9tUEh6NM8VI4h8aU | différentes |
| instance-id | tp1-ubuntu-app01-v1 | tp1-ubuntu-app02-v1 | distincts |
| `/etc/tp-instance` | Instance : app01 | Instance : app02 | personnalisé |
| `/opt/tp1/version.txt` | v1 | v1 | commun conservé |
| cloud-init | done, errors: [] | done | sans erreur |

Le template est resté inchangé : `sha256sum -c` affiche OK (`preuves/template-unchanged.txt`). Preuves : `preuves/app01-*.txt`, `app02-*.txt`, `app-dhcp-leases.txt`.

Réponses :
1. Commun : logiciels, version applicative, clé publique utilisateur. Unique : hostname, machine-id, clés SSH hôte, instance-id, MAC, UUID.
2. La clé utilisateur authentifie une personne (peut être partagée entre ses serveurs) ; la clé hôte identifie un serveur et doit être unique.
3. Le nom libvirt est un nom de gestion côté hôte, indépendant du hostname Linux défini dans l'OS (ici par cloud-init).
4. Réutiliser le même instance-id sur un disque déjà initialisé : cloud-init considère l'instance déjà configurée et ne réapplique pas la personnalisation.
5. Le déploiement généralisé produit des identités distinctes automatiquement, contrairement au clonage non généralisé (conflit d'IP et clés dupliquées observés en partie C).

## 8. Formats RAW et QCOW2 (Partie G)

| Image | Taille virtuelle | Taille apparente (`ls`) | Occupation réelle (`du`) |
|---|---|---|---|
| disque-raw.img | 5 GiB | 5,0 Go | 4 Ko |
| disque-qcow2.qcow2 | 5 GiB | 193 Ko | 196 Ko |
| disque-converti.qcow2 | 5 GiB | 192 Ko | 196 Ko |

`qemu-img compare` : « Images are identical » (contenu logique identique). Preuves : `formats/*.txt`.

Réponses :
1. Un RAW de 5 Gio peut occuper peu : le fichier est sparse, les zones non écrites ne sont pas allouées.
2. « RAW occupe toujours toute sa capacité » est faux : `ls` indique 5,0 Go, `du` 4 Ko.
3. QCOW2 est un format de conteneur : ce disque est vide, sans OS.
4. Convertir ne généralise pas : machine-id, clés et comptes sont copiés. La généralisation se fait avec virt-sysprep et cloud-init.
5. Un template peut être en RAW, mais QCOW2 apporte allocation dynamique, backing files et snapshots.
6. Convertir un disque en cours d'écriture donne une image incohérente et QEMU verrouille le fichier.

## 9. Études de cas (Partie H)

1. **Test d'une mise à jour risquée** : clone complet en environnement isolé. Risque : identités dupliquées. Vérifier MAC, hostname et isolement réseau.
2. **Vingt VM identiques** : template généralisé et personnalisation par instance. Risque : template mal nettoyé. Vérifier machine-id et clés SSH distincts.
3. **Conserver un système avant migration** : image cohérente (VM arrêtée) et XML. Risque : disques secondaires ou NVRAM oubliés. Test de restauration obligatoire.
4. **QCOW2 vide** : installer depuis une ISO ou partir d'une image d'OS compatible ; un disque vide n'est pas amorçable.
5. **Base pour plusieurs équipes** : template généralisé, documenté, audité et versionné. Risque : comptes ou secrets restants.
6. **Application sur trois disques et base de données** : sauvegarde cohérente de l'ensemble (disques, données, configuration). Un disque système seul ne suffit pas.
7. **Cinq VM temporaires** : clones liés à une base immuable. Risque : dépendance à la chaîne de backing files (`qemu-img info --backing-chain`).
8. **Nouvelle MAC mais hostname et clé SSH identiques** : le clonage n'a pas échoué ; il renouvelle les identités matérielles, pas celles de l'OS (observé en partie C).

## 10. Difficultés rencontrées

| Problème | Diagnostic | Solution |
|---|---|---|
| Nested impossible dans VirtualBox | « Un hyperviseur a été détecté » : Hyper-V actif sous Windows | Entrée de démarrage Windows sans Hyper-V, `--nested-hw-virt on` ; Docker intact sur l'entrée normale |
| `apt update` en erreur | `Network is unreachable` en IPv6 (NAT VirtualBox) | `Acquire::ForceIPv4 "true"` |
| Échec de l'installation à `installing kernel` | Journal curtin : `Failed to fetch ... Network is unreachable` (IPv6) | `net.ipv6.conf.*.disable_ipv6=1` sur l'hôte, VM recréée avec 3072 Mio |
| Même IP pour source et clone | DUID dérivé du machine-id dupliqué | Documenté ; une seule VM à la fois, puis template généralisé |
| Guru Meditation VirtualBox | Instabilité du KVM imbriqué, arrêt brutal de l'hôte | Relance, `qemu-img check` |
| Source corrompue (86 erreurs refcount) | Arrêt brutal pendant l'écriture | Sauvegarde puis `qemu-img check -r all` : plus d'erreur |
| Disque hôte plein (0 octet) | Images de 4,5 à 16 Go cumulées | Suppression de l'ISO en double, de restore01 et du clone (preuves conservées) |

## 11. Conclusion

- Je choisis un **clone** quand je veux reproduire rapidement un environnement pour un test, dans un réseau isolé, en acceptant que les identités internes soient dupliquées.
- Je choisis un **template** quand je dois déployer plusieurs serveurs standardisés : la référence est généralisée et chaque instance est personnalisée au premier démarrage.
- Je choisis une **image** quand je veux conserver ou transférer le contenu d'un disque système. Une image seule n'est pas une sauvegarde de production complète.

## Contenu du dépôt

- `preuves/` : sorties de commandes et fichiers XML.
- `captures/` : captures d'écran.
- `formats/` : sorties `qemu-img` de la partie G (les `.img` et `.qcow2` ne sont pas versionnés).
- Aucun fichier `.qcow2`, `.iso`, clé privée ou mot de passe n'est versionné.
