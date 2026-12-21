# PlainKit apps for TerraMaster TOS 7

Docker app packages for the TerraMaster TOS 7 App Center. Each package wraps an unmodified
open-source project's official Docker Hub image and adds only the TOS 7 packaging files
(`config.ini`, language file, icon, `docker-compose.yml`).

| App | Upstream | License | Port |
|---|---|---|---|
| [Memos](apps/plainkit-memos) | [usememos/memos](https://github.com/usememos/memos) | MIT | 15230 |
| [LocalAI](apps/plainkit-localai) | [mudler/LocalAI](https://github.com/mudler/LocalAI) | MIT | 18080 |
| [Pinchflat](apps/plainkit-pinchflat) | [kieraneglin/pinchflat](https://github.com/kieraneglin/pinchflat) | AGPL-3.0 | 18945 |
| [Lunalytics](apps/plainkit-lunalytics) | [KSJaay/Lunalytics](https://github.com/KSJaay/Lunalytics) | AGPL-3.0 | 12308 |
| [MQTTX Web](apps/plainkit-mqttx) | [emqx/MQTTX](https://github.com/emqx/MQTTX) | Apache-2.0 | 18883 |
| [ZenNotes](apps/plainkit-zennotes) | [ZenNotes/zennotes](https://github.com/ZenNotes/zennotes) | MIT | 17878 |
| [PicoClaw](apps/plainkit-picoclaw) | [sipeed/picoclaw](https://github.com/sipeed/picoclaw) | MIT | 18800 |
| [Sportarr](apps/plainkit-sportarr) | [Sportarr/Sportarr](https://github.com/Sportarr/Sportarr) | GPL-3.0 | 11867 |
| [Tududi](apps/plainkit-tududi) | [chrisvel/tududi](https://github.com/chrisvel/tududi) | MIT | 13002 |
| [CTFd](apps/plainkit-ctfd) | [CTFd/CTFd](https://github.com/CTFd/CTFd) | Apache-2.0 | 18000 |
| [Semaphore UI](apps/plainkit-semaphore) | [semaphoreui/semaphore](https://github.com/semaphoreui/semaphore) | MIT | 13000 |
| [Silo](apps/plainkit-silo) | [pgsty/silo](https://github.com/pgsty/silo) | AGPL-3.0 | 19001 |
| [Halo](apps/plainkit-halo) | [halo-dev/halo](https://github.com/halo-dev/halo) | GPL-3.0 | 18090 |
| [OmniTools](apps/plainkit-omnitools) | [iib0011/omni-tools](https://github.com/iib0011/omni-tools) | MIT | 18083 |
| [Zipline](apps/plainkit-zipline) | [diced/zipline](https://github.com/diced/zipline) | MIT | 13300 |
| [Snipe-IT](apps/plainkit-snipeit) | [grokability/snipe-it](https://github.com/grokability/snipe-it) | AGPL-3.0 | 18086 |
| [NetBox](apps/plainkit-netbox) | [netbox-community/netbox](https://github.com/netbox-community/netbox) | Apache-2.0 | 18087 |
| [Leantime](apps/plainkit-leantime) | [Leantime/leantime](https://github.com/Leantime/leantime) | AGPL-3.0 | 18088 |
| [rotki](apps/plainkit-rotki) | [rotki/rotki](https://github.com/rotki/rotki) | AGPL-3.0 | 18091 |
| [OliveTin](apps/plainkit-olivetin) | [OliveTin/OliveTin](https://github.com/OliveTin/OliveTin) | AGPL-3.0 | 11337 |
| [Odoo](apps/plainkit-odoo) | [odoo/odoo](https://github.com/odoo/odoo) | LGPL-3.0 | 18092 |
| [Guacamole](apps/plainkit-guacamole) | [apache/guacamole-client](https://github.com/apache/guacamole-client) | Apache-2.0 | 18093 |
| [WordPress](apps/plainkit-wordpress) | [WordPress/WordPress](https://github.com/WordPress/WordPress) | GPL-2.0-or-later | 18094 |
| [MIND](apps/plainkit-mind) | [Casvt/MIND](https://github.com/Casvt/MIND) | GPL-3.0 | 18095 |
| [OpenHabitTracker](apps/plainkit-openhabittracker) | [Jinjinov/OpenHabitTracker](https://github.com/Jinjinov/OpenHabitTracker) | GPL-3.0 | 18096 |
| [titra](apps/plainkit-titra) | [titraio/titra](https://github.com/titraio/titra) | AGPL-3.0 | 18097 |
| [Rocket.Chat](apps/plainkit-rocketchat) | [RocketChat/Rocket.Chat](https://github.com/RocketChat/Rocket.Chat) | MIT | 18098 |
| [Koel](apps/plainkit-koel) | [koel/koel](https://github.com/koel/koel) | MIT | 18099 |
| [Vane](apps/plainkit-vane) | [ItzCrazyKns/Vane](https://github.com/ItzCrazyKns/Vane) | MIT | 18100 |
| [Tube Archivist](apps/plainkit-tubearchivist) | [tubearchivist/tubearchivist](https://github.com/tubearchivist/tubearchivist) | GPL-3.0 | 18101 |
| [Mattermost](apps/plainkit-mattermost) (x86_64 only) | [mattermost/mattermost](https://github.com/mattermost/mattermost) | AGPL-3.0 / MIT | 18102 |
| [Reitti](apps/plainkit-reitti) | [dedicatedcode/reitti](https://github.com/dedicatedcode/reitti) | AGPL-3.0 | 18103 |
| [TREK](apps/plainkit-trek) | [liketrek/TREK](https://github.com/liketrek/TREK) | AGPL-3.0 | 18104 |
| [Flagsmith](apps/plainkit-flagsmith) | [Flagsmith/flagsmith](https://github.com/Flagsmith/flagsmith) | BSD-3-Clause | 18105 |
| [Tolgee](apps/plainkit-tolgee) | [tolgee/tolgee-platform](https://github.com/tolgee/tolgee-platform) | Apache-2.0 | 18106 |
| [Hasura GraphQL Engine](apps/plainkit-hasura) | [hasura/graphql-engine](https://github.com/hasura/graphql-engine) | Apache-2.0 | 18107 |
| [Libredesk](apps/plainkit-libredesk) | [abhinavxd/libredesk](https://github.com/abhinavxd/libredesk) | AGPL-3.0 | 18108 |
| [Wishlist](apps/plainkit-wishlist) | [cmintey/wishlist](https://github.com/cmintey/wishlist) | MIT | 18109 |
| [DVinyl](apps/plainkit-dvinyl) | [Kyonew/DVinyl](https://github.com/Kyonew/DVinyl) | MIT | 18110 |
| [Weblate](apps/plainkit-weblate) | [WeblateOrg/weblate](https://github.com/WeblateOrg/weblate) | GPL-3.0 | 18111 |
| [Christmas Community](apps/plainkit-christmas-community) | [Wingysam/Christmas-Community](https://github.com/Wingysam/Christmas-Community) | AGPL-3.0 | 18112 |
| [TimeTracker](apps/plainkit-timetracker) | [drytrix/TimeTracker](https://github.com/drytrix/TimeTracker) | GPL-3.0 | 18113 |
| [LibreBooking](apps/plainkit-librebooking) | [LibreBooking/librebooking](https://github.com/LibreBooking/librebooking) | GPL-3.0 | 18114 |
| [farmOS](apps/plainkit-farmos) | [farmOS/farmOS](https://github.com/farmOS/farmOS) | GPL-2.0-or-later | 18115 |
| [LedgerSMB](apps/plainkit-ledgersmb) | [ledgersmb/LedgerSMB](https://github.com/ledgersmb/LedgerSMB) | GPL-2.0 | 18116 |
| [TrailBase](apps/plainkit-trailbase) | [trailbaseio/trailbase](https://github.com/trailbaseio/trailbase) | OSL-3.0 | 18117 |
| [Traduora](apps/plainkit-traduora) | [ever-co/traduora](https://github.com/ever-co/traduora) | AGPL-3.0 | 18118 |
| [ThingsBoard](apps/plainkit-thingsboard) | [thingsboard/thingsboard](https://github.com/thingsboard/thingsboard) | Apache-2.0 | 18119 |
| [Youtarr](apps/plainkit-youtarr) | [DialmasterOrg/Youtarr](https://github.com/DialmasterOrg/Youtarr) | ISC | 18120 |
| [Joomla](apps/plainkit-joomla) | [joomla/joomla-cms](https://github.com/joomla/joomla-cms) | GPL-2.0-or-later | 18121 |
| [Dolibarr](apps/plainkit-dolibarr) | [Dolibarr/dolibarr](https://github.com/Dolibarr/dolibarr) | GPL-3.0-or-later | 18122 |
| [EspoCRM](apps/plainkit-espocrm) | [espocrm/espocrm](https://github.com/espocrm/espocrm) | AGPL-3.0-or-later | 18123 |
| [phpIPAM](apps/plainkit-phpipam) | [phpipam/phpipam](https://github.com/phpipam/phpipam) | GPL-3.0-only | 18124 |
| [Seatsurfing](apps/plainkit-seatsurfing) | [seatsurfing/seatsurfing](https://github.com/seatsurfing/seatsurfing) | GPL-3.0 | 18125 |
| [Rustrak](apps/plainkit-rustrak) | [rustrak/rustrak](https://github.com/rustrak/rustrak) | AGPL-3.0-only | 18126 |
| [Traccar](apps/plainkit-traccar) | [traccar/traccar](https://github.com/traccar/traccar) | Apache-2.0 | 18127 |
| [Matomo](apps/plainkit-matomo) | [matomo-org/matomo](https://github.com/matomo-org/matomo) | GPL-3.0-or-later | 18128 |
| [solidtime](apps/plainkit-solidtime) | [solidtime-io/solidtime](https://github.com/solidtime-io/solidtime) | AGPL-3.0-or-later | 18129 |
| [Bar Assistant](apps/plainkit-barassistant) | [karlomikus/bar-assistant](https://github.com/karlomikus/bar-assistant) | MIT | 18130 |
| [Chevereto](apps/plainkit-chevereto) | [chevereto/chevereto](https://github.com/chevereto/chevereto) | AGPL-3.0 | 18131 |
| [GlitchTip](apps/plainkit-glitchtip) | [glitchtip/glitchtip-backend](https://gitlab.com/glitchtip/glitchtip-backend) | MIT | 18132 |
| [Tamari](apps/plainkit-tamari) | [alexbates/Tamari](https://github.com/alexbates/Tamari) | GPL-3.0 | 18133 |
| [youtube-dl-nas](apps/plainkit-youtubedlnas) | [hyeonsangjeon/youtube-dl-nas](https://github.com/hyeonsangjeon/youtube-dl-nas) | MIT | 18134 |
| [myTinyTodo](apps/plainkit-mytinytodo) | [maxpozdeev/mytinytodo](https://github.com/maxpozdeev/mytinytodo) | GPL-2.0-or-later | 18135 |
| [Plainpad](apps/plainkit-plainpad) | [alextselegidis/plainpad](https://github.com/alextselegidis/plainpad) | GPL-3.0 | 18136 |
| [SolidInvoice](apps/plainkit-solidinvoice) | [SolidInvoice/SolidInvoice](https://github.com/SolidInvoice/SolidInvoice) | MIT | 18137 |
| [ProjectSend](apps/plainkit-projectsend) | [projectsend/projectsend](https://github.com/projectsend/projectsend) | GPL-2.0-or-later | 18138 |
| [Easy!Appointments](apps/plainkit-easyappointments) | [alextselegidis/easyappointments](https://github.com/alextselegidis/easyappointments) | GPL-3.0 | 18139 |
| [phpList](apps/plainkit-phplist) | [phpList/phplist3](https://github.com/phpList/phplist3) | AGPL-3.0 | 18140 |
| [mosparo](apps/plainkit-mosparo) | [mosparo/mosparo](https://github.com/mosparo/mosparo) | MIT | 18141 |
| [Backdrop CMS](apps/plainkit-backdrop) | [backdrop/backdrop](https://github.com/backdrop/backdrop) | GPL-2.0-or-later | 18142 |
| [Raneto](apps/plainkit-raneto) | [ryanlelek/Raneto](https://github.com/ryanlelek/Raneto) | MIT | 18143 |
| [ZNC](apps/plainkit-znc) | [znc/znc](https://github.com/znc/znc) | Apache-2.0 | 18144 |
| [Pydio Cells](apps/plainkit-cells) | [pydio/cells](https://github.com/pydio/cells) | AGPL-3.0 | 18145 |
| [Ampache](apps/plainkit-ampache) | [ampache/ampache](https://github.com/ampache/ampache) | AGPL-3.0 | 18146 |
| [Nimbus](apps/plainkit-nimbus) | [Turbootzz/Nimbus](https://github.com/Turbootzz/Nimbus) | AGPL-3.0 | 18147 |
| [ejabberd](apps/plainkit-ejabberd) | [processone/ejabberd](https://github.com/processone/ejabberd) | GPL-2.0-or-later | 18148 |
| [Group-Office](apps/plainkit-groupoffice) | [Intermesh/groupoffice](https://github.com/Intermesh/groupoffice) | AGPL-3.0 | 18150 |
| [LimeSurvey](apps/plainkit-limesurvey) | [LimeSurvey/LimeSurvey](https://github.com/LimeSurvey/LimeSurvey) | GPL-2.0-or-later | 18151 |
| [GLPI](apps/plainkit-glpi) | [glpi-project/glpi](https://github.com/glpi-project/glpi) | GPL-3.0-or-later | 18152 |
| [Black Candy](apps/plainkit-blackcandy) | [blackcandy-org/blackcandy](https://github.com/blackcandy-org/blackcandy) | MIT | 18153 |
| [Flarum](apps/plainkit-flarum) | [flarum/flarum](https://github.com/flarum/flarum) | MIT | 18154 |
| [Casdoor](apps/plainkit-casdoor) | [casdoor/casdoor](https://github.com/casdoor/casdoor) | Apache-2.0 | 18155 |
| [Review Board](apps/plainkit-reviewboard) | [reviewboard/reviewboard](https://github.com/reviewboard/reviewboard) | MIT | 18156 |
| [LibreNMS](apps/plainkit-librenms) | [librenms/librenms](https://github.com/librenms/librenms) | GPL-3.0 | 18157 |
| [Kuvasz](apps/plainkit-kuvasz) | [kuvasz-uptime/kuvasz](https://github.com/kuvasz-uptime/kuvasz) | AGPL-3.0 | 18158 |
| [mitmproxy](apps/plainkit-mitmproxy) | [mitmproxy/mitmproxy](https://github.com/mitmproxy/mitmproxy) | MIT | 18159 (proxy 18160) |
| [Shimmie2](apps/plainkit-shimmie2) | [shish/shimmie2](https://github.com/shish/shimmie2) | GPL-2.0-or-later | 18161 |
| [Domain Watchdog](apps/plainkit-domainwatchdog) | [maelgangloff/domain-watchdog](https://github.com/maelgangloff/domain-watchdog) | AGPL-3.0-or-later | 18162 |
| [OxiCloud](apps/plainkit-oxicloud) | [AtalayaLabs/OxiCloud](https://github.com/AtalayaLabs/OxiCloud) | MIT | 18163 |
| [FlexGet](apps/plainkit-flexget) | [Flexget/Flexget](https://github.com/Flexget/Flexget) | MIT | 18164 |
| [DroppedNeedle](apps/plainkit-droppedneedle) | [DroppedNeedle/DroppedNeedle](https://github.com/DroppedNeedle/DroppedNeedle) | AGPL-3.0 | 18165 |
| [SonarQube Community Build](apps/plainkit-sonarqube) | [SonarSource/sonarqube](https://github.com/SonarSource/sonarqube) | LGPL-3.0 | 18166 |
| [Dependency-Track](apps/plainkit-dependencytrack) | [DependencyTrack/dependency-track](https://github.com/DependencyTrack/dependency-track) | Apache-2.0 | 18167 |
| [Koito](apps/plainkit-koito) | [gabehf/koito](https://github.com/gabehf/koito) | MIT | 18168 |
| [Open Archiver](apps/plainkit-openarchiver) | [LogicLabs-OU/OpenArchiver](https://github.com/LogicLabs-OU/OpenArchiver) | AGPL-3.0 | 18169 |
| [Tianji](apps/plainkit-tianji) | [msgbyte/tianji](https://github.com/msgbyte/tianji) | Apache-2.0 | 18170 |
| [Excaliself](apps/plainkit-excaliself) | [maciekzygmunt/excaliself](https://github.com/maciekzygmunt/excaliself) | MIT | 18171 |
| [Diarum](apps/plainkit-diarum) | [songtianlun/diarum](https://github.com/songtianlun/diarum) | Apache-2.0 | 18172 |
| [Attic](apps/plainkit-attic) | [lmmendes/attic](https://github.com/lmmendes/attic) | MIT | 18173 |
| [It's MyTabs](apps/plainkit-its-mytabs) | [louislam/its-mytabs](https://github.com/louislam/its-mytabs) | MIT | 18174 |
| [Nowen Note](apps/plainkit-nowen-note) | [cropflre/nowen-note](https://github.com/cropflre/nowen-note) | GPL-3.0 | 18175 |
| [Fidus Writer](apps/plainkit-fidus-writer) | [fiduswriter/fiduswriter](https://github.com/fiduswriter/fiduswriter) | AGPL-3.0 | 18176 |
| [DefectDojo](apps/plainkit-defectdojo) | [DefectDojo/django-DefectDojo](https://github.com/DefectDojo/django-DefectDojo) | BSD-3-Clause | 18177 |
| [Glass Keep](apps/plainkit-glass-keep) | [nikunjsingh93/react-glass-keep](https://github.com/nikunjsingh93/react-glass-keep) | MIT | 18178 |
| [PriceBuddy](apps/plainkit-pricebuddy) | [jez500/pricebuddy](https://github.com/jez500/pricebuddy) | GPL-3.0 | 18179 |
| [TradeTally](apps/plainkit-tradetally) | [GeneBO98/tradetally](https://github.com/GeneBO98/tradetally) | Apache-2.0 | 18180 |
| [DomainMOD](apps/plainkit-domainmod) | [domainmod/domainmod](https://github.com/domainmod/domainmod) | GPL-3.0 | 18181 |
| [RSSBox](apps/plainkit-rssbox) | [versun/rssbox](https://github.com/versun/rssbox) | GPL-3.0 | 18182 |
| [Comigo](apps/plainkit-comigo) | [yumenaka/comigo](https://github.com/yumenaka/comigo) | MIT | 18183 |
| [mkcert Web UI](apps/plainkit-mkcertweb) | [jeffcaldwellca/mkcertWeb](https://github.com/jeffcaldwellca/mkcertWeb) | GPL-3.0 | 18184 |
| [Apache HertzBeat](apps/plainkit-hertzbeat) | [apache/hertzbeat](https://github.com/apache/hertzbeat) | Apache-2.0 | 18185 |
| [Elsa Workflows](apps/plainkit-elsa) | [elsa-workflows/elsa-core](https://github.com/elsa-workflows/elsa-core) | MIT | 18186 |
| [Fast Note Sync](apps/plainkit-fast-note-sync) | [haierkeys/fast-note-sync-service](https://github.com/haierkeys/fast-note-sync-service) | Apache-2.0 | 18187 |
| [Certd](apps/plainkit-certd) | [certd/certd](https://github.com/certd/certd) | AGPL-3.0 | 18189 |
| [Nacos](apps/plainkit-nacos) | [alibaba/nacos](https://github.com/alibaba/nacos) | Apache-2.0 | 18188 |
| [PeerBanHelper](apps/plainkit-peerbanhelper) | [PBH-BTN/PeerBanHelper](https://github.com/PBH-BTN/PeerBanHelper) | GPL-3.0 | 18190 |
| [VanBlog](apps/plainkit-vanblog) | [Mereithhh/vanblog](https://github.com/Mereithhh/vanblog) | GPL-3.0 | 18191 |
| [Domain Admin](apps/plainkit-domain-monitor) | [dromara/domain-admin](https://github.com/dromara/domain-admin) | MIT | 18192 |
| [Galette](apps/plainkit-galette) | [galette/galette](https://github.com/galette/galette) | GPL-3.0 | 18193 |
| [SolidPing](apps/plainkit-solidping) | [fclairamb/solidping](https://github.com/fclairamb/solidping) | AGPL-3.0 | 18194 |
| [PageSpy](apps/plainkit-pagespy) | [HuolalaTech/page-spy-web](https://github.com/HuolalaTech/page-spy-web) | MIT | 18195 |
| [beancount-gs](apps/plainkit-beancount-gs) | [BaoXuebin/beancount-gs](https://github.com/BaoXuebin/beancount-gs) | MIT | 18196 |
| [Ultimate CA Manager](apps/plainkit-ultimate-ca-manager) | [NeySlim/ultimate-ca-manager](https://github.com/NeySlim/ultimate-ca-manager) | AGPL-3.0 | 18197 |
| [Thunderdome](apps/plainkit-thunderdome) | [StevenWeathers/thunderdome-planning-poker](https://github.com/StevenWeathers/thunderdome-planning-poker) | Apache-2.0 | 18199 |
| [GROWI](apps/plainkit-growi) | [growilabs/growi](https://github.com/growilabs/growi) | MIT | 18200 |
| [ChurchCRM](apps/plainkit-churchcrm) | [ChurchCRM/CRM](https://github.com/ChurchCRM/CRM) | MIT | 18201 |
| [Phproject](apps/plainkit-phproject) | [Alanaktion/phproject](https://github.com/Alanaktion/phproject) | GPL-3.0 | 18202 |
| [Pixtale](apps/plainkit-pixtale) | [aslost/pixtale](https://github.com/aslost/pixtale) | AGPL-3.0 | 18203 |
| [Poweradmin](apps/plainkit-powerdns) | [poweradmin/poweradmin](https://github.com/poweradmin/poweradmin) | GPL-3.0 | 18204 |
| [Netdisco](apps/plainkit-netdisco) | [netdisco/netdisco](https://github.com/netdisco/netdisco) | BSD-3-Clause | 18206 |
| [UJCMS](apps/plainkit-ujcms) | [dromara/ujcms](https://github.com/dromara/ujcms) | GPL-3.0 | 18207 |
| [openNAMU](apps/plainkit-opennamu) | [openNAMU/openNAMU](https://github.com/openNAMU/openNAMU) | BSD-3-Clause | 18208 |
| [Kolibri](apps/plainkit-kolibri) | [learningequality/kolibri](https://github.com/learningequality/kolibri) | MIT | 18209 |
| [BBS-GO](apps/plainkit-bbs-go) | [mlogclub/bbs-go](https://github.com/mlogclub/bbs-go) | GPL-3.0 | 18211 |
| [Alerta](apps/plainkit-alerta) | [alerta/alerta](https://github.com/alerta/alerta) | Apache-2.0 | 18212 |
| [Ralph](apps/plainkit-ralph) | [allegro/ralph](https://github.com/allegro/ralph) | Apache-2.0 | 18213 |
| [Goploy](apps/plainkit-goploy) | [zhenorzz/goploy](https://github.com/zhenorzz/goploy) | GPL-3.0 | 18214 |
| [Espial](apps/plainkit-espial) | [jonschoning/espial](https://github.com/jonschoning/espial) | AGPL-3.0 | 18215 |
| [Euterpe](apps/plainkit-euterpe) | [ironsmile/euterpe](https://github.com/ironsmile/euterpe) | GPL-3.0 | 18216 |
| [FolderHost](apps/plainkit-folderhost) | [MertJSX/folderhost](https://github.com/MertJSX/folderhost) | GPL-3.0 | 18217 |
| [GitSave](apps/plainkit-gitsave) | [TimWitzdam/GitSave](https://github.com/TimWitzdam/GitSave) | Apache-2.0 | 18218 |
| [LinOTP](apps/plainkit-linotp) | [LinOTP/LinOTP](https://github.com/LinOTP/LinOTP) | AGPL-3.0 | 18219 |
| [django-ca](apps/plainkit-django-ca) | [mathiasertl/django-ca](https://github.com/mathiasertl/django-ca) | GPL-3.0 | 18220 |
| [Leafplayer](apps/plainkit-leafplayer) | [paulschwoerer/leafplayer](https://github.com/paulschwoerer/leafplayer) | MIT | 18221 |
| [MyBB](apps/plainkit-mybb) | [mybb/mybb](https://github.com/mybb/mybb) | LGPL-3.0 | 18222 |
| [Raytha](apps/plainkit-raytha) | [RaythaHQ/raytha](https://github.com/RaythaHQ/raytha) | MIT | 18223 |
| [Winter CMS](apps/plainkit-winter) | [wintercms/winter](https://github.com/wintercms/winter) | MIT | 18224 |
| [Vito](apps/plainkit-vito) | [vitodeploy/vito](https://github.com/vitodeploy/vito) | AGPL-3.0 | 18225 |
| [Habitat](apps/plainkit-habitat) | [carlnewton/habitat](https://github.com/carlnewton/habitat) | AGPL-3.0 | 18226 |
| [GlobaLeaks](apps/plainkit-globaleaks) | [globaleaks/globaleaks-whistleblowing-software](https://github.com/globaleaks/globaleaks-whistleblowing-software) | AGPL-3.0 | 18227 |
| [wikmd](apps/plainkit-wikmd) | [Linbreux/wikmd](https://github.com/Linbreux/wikmd) | MIT | 18228 |
| [OmniSight](apps/plainkit-omnisight) | [caglaryalcin/OmniSight](https://github.com/caglaryalcin/OmniSight) | GPL-2.0 | 18229 |
| [Cashbook](apps/plainkit-cashbook) | [dingdangdog/cashbook](https://github.com/dingdangdog/cashbook) | MIT | 18230 |
| [Huntly](apps/plainkit-huntly) | [lcomplete/huntly](https://github.com/lcomplete/huntly) | Apache-2.0 | 18231 |
| [Airstation](apps/plainkit-airstation) | [cheatsnake/airstation](https://github.com/cheatsnake/airstation) | MIT | 18232 |
| [Wally](apps/plainkit-wally) | [polius/Wally](https://github.com/polius/Wally) | MIT | 18233 |
| [Knitting Library](apps/plainkit-knitting) | [ZeetLex/knitting-library](https://github.com/ZeetLex/knitting-library) | MIT | 18234 |
| [nuget-server](apps/plainkit-nuget) | [kekyo/nuget-server](https://github.com/kekyo/nuget-server) | MIT | 18235 |
| [Weight Tracker](apps/plainkit-weighttracker) | [Yusseiin/WeightTracker](https://github.com/Yusseiin/WeightTracker) | MIT | 18236 |
| [easyReader](apps/plainkit-easyreader) | [zmfy/easy-Reader](https://github.com/zmfy/easy-Reader) | MIT | 18237 |

Packages are published as GitHub Release assets (`<id>_x86_64.tar.gz`, `<id>_aarch64.tar.gz` + `.sha256`).
All apps run as a non-root user (`1000:1000`), without privileged mode or host networking, and keep
their data under `/Volume<N>/DockerAppData/<id>/`. One exception, noted in its README: the Goploy
container starts as root only to add that user to `/etc/passwd` (its ssh client needs it), then
switches to `1000:1000`.

Build: `python build.py [id]`. The packaging files in this repository are MIT licensed; each upstream
application keeps its own license.

Privacy: [privacy policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/). Help pages: https://xietoutou.github.io/plainkit-tos7-apps/. The packages add no telemetry, all data stays on your NAS.
