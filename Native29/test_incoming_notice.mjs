import test from 'node:test';import assert from 'node:assert/strict';import {readFileSync} from 'node:fs';
const alert=readFileSync('android/app/src/main/java/com/fs/mesajlasma/CallAlert.java','utf8');
const center=readFileSync('android/app/src/main/java/com/fs/mesajlasma/AudioCenter.java','utf8');
const push=readFileSync('android/app/src/push/java/com/fs/mesajlasma/FirebasePush.java','utf8');
test('CallStyle is only selected when a permitted full-screen intent will be set',()=>{
 assert.match(alert,/boolean fullScreenEligible=fullScreen&&selected\.getImportance\(\)>=NotificationManager\.IMPORTANCE_HIGH&&canFullScreen\(manager\);/);
 assert.match(alert,/if\(Build\.VERSION\.SDK_INT>=31&&fullScreenEligible\)\{Person\.Builder who=/);
 assert.match(alert,/if\(fullScreenEligible\)builder\.setFullScreenIntent\(open,true\)/);
 assert.match(alert,/else\{builder\.addAction\(new Notification\.Action\.Builder\(null,"Reddet",decline\)\.build\(\)\)\.addAction\(new Notification\.Action\.Builder\(null,"Yanıtla",answer\)\.build\(\)\);\}/);
});
test('normal notification remains available if Android refuses the foreground service',()=>{
 assert.match(center,/n\.notify\(NOTICE,screen\);/);
 assert.match(center,/catch\(RuntimeException e\)\{log\(c,"CALL: service denied; using Android notification "\+e\.getClass\(\)\.getSimpleName\(\)\);n\.cancel\(NOTICE\);n\.notify\(NOTICE,original\);\}/);
 assert.match(center,/if\(vibrate\)buzz\(this\)/);
});
test('FCM diagnostic separates missing invitation, fetch failures, and actual rejected post',()=>{
 assert.match(push,/verified call absent; kind=/);
 assert.match(push,/verified fetch failed /);
 assert.match(push,/availability or device session changed during fetch/);
 assert.match(alert,/notification post failed "\+\w+\.getClass\(\)\.getSimpleName\(\)/);
});
