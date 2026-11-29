# Camera JVM test package correction

Build 154 passed the DOM, UI, Node, every Python regression group (including the narrow administrator layout and file-backed camera provider), native syntax, and all seven existing JVM suites. CameraCaptureFile compiled successfully, but its test declared no package while the runner invoked com.fs.mesajlasma.CameraCaptureFileTest.

Declare the existing com.fs.mesajlasma package on that test. No production camera logic, test assertion, runner command, mandatory gate or signing configuration changes. Update the pinned source manifest and overlay checksum.

Locally compile and execute all eight native policy suites with the same fully qualified main-class names as CI, using Eclipse compiler on Java 21 because local javac is unavailable. Full CI remains mandatory; no new APK or live deployment is claimed before it completes.
