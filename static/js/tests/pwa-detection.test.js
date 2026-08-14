"use strict";const assert=require("node:assert/strict"),pwa=require("../pwa-detection.js");
const uas={chrome:"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/128.0.0.0 Safari/537.36",edge:"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/128.0 Safari/537.36 Edg/128.0",chromeAndroid:"Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 Chrome/128.0 Mobile Safari/537.36",iphone:"Mozilla/5.0 (iPhone; CPU iPhone OS 17_6 like Mac OS X) AppleWebKit/605.1.15 Version/17.6 Mobile/15E148 Safari/604.1",ipad:"Mozilla/5.0 (iPad; CPU OS 17_6 like Mac OS X) AppleWebKit/605.1.15 Version/17.6 Mobile/15E148 Safari/604.1",ipadDesktop:"Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15) AppleWebKit/605.1.15 Version/17.6 Safari/605.1.15",safariMac:"Mozilla/5.0 (Macintosh; Intel Mac OS X 14_6) AppleWebKit/605.1.15 Version/17.6 Safari/605.1.15",firefox:"Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:129.0) Gecko/20100101 Firefox/129.0",firefoxAndroid:"Mozilla/5.0 (Android 14; Mobile; rv:129.0) Gecko/129.0 Firefox/129.0",samsung:"Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 SamsungBrowser/25.0 Chrome/121.0 Mobile Safari/537.36",chromium:"Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chromium/128.0 Safari/537.36"};
function detect(userAgent,extra={}){return pwa.detect({userAgent,platform:extra.platform||"",maxTouchPoints:extra.maxTouchPoints||0,displayStandalone:Boolean(extra.displayStandalone),navigatorStandalone:Boolean(extra.navigatorStandalone)})}
assert.deepEqual([detect(uas.chrome).browser,detect(uas.chrome).mode],["chrome","prompt-only"]);
assert.equal(detect(uas.chrome,{displayStandalone:true}).installed,true);
assert.deepEqual([detect(uas.edge).browser,detect(uas.edge).mode],["edge","prompt-only"]);
assert.deepEqual([detect(uas.chromeAndroid).platform,detect(uas.chromeAndroid).mode],["android","android-prompt-or-instructions"]);
assert.deepEqual([detect(uas.iphone).platform,detect(uas.iphone).mode],["iphone","ios-instructions"]);
assert.equal(detect(uas.iphone,{navigatorStandalone:true}).mode,"none");
assert.deepEqual([detect(uas.ipad).platform,detect(uas.ipad).mode],["ipad","ios-instructions"]);
assert.deepEqual([detect(uas.ipadDesktop,{platform:"MacIntel",maxTouchPoints:5}).platform,detect(uas.ipadDesktop,{platform:"MacIntel",maxTouchPoints:5}).mode],["ipad","ios-instructions"]);
assert.equal(detect(uas.safariMac,{platform:"MacIntel"}).mode,"macos-instructions");
assert.equal(detect(uas.firefox).mode,"none");
assert.equal(detect(uas.firefoxAndroid).mode,"firefox-android-instructions");
assert.deepEqual([detect(uas.samsung).browser,detect(uas.samsung).mode],["samsung","samsung-instructions"]);
assert.deepEqual([detect(uas.chromium).browser,detect(uas.chromium).mode],["chromium","prompt-only"]);
assert.equal(pwa.content(detect(uas.iphone),false).icon,"share");assert.equal(pwa.content(detect(uas.chrome),false),null);assert.equal(pwa.content(detect(uas.chrome),true).action,"prompt");
console.log("PWA detection: 13 cenários aprovados.");
