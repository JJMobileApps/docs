"""Context corrections after machine translation; run before build.py."""
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent
overrides={
 'ja':{
  'backup-profile.options.row1.body':'この設定が表示される場合、サーバーのゴミ箱にあるファイルの復元と再アップロードを試みます。サーバー上でファイルを削除した状態のままにするには、この設定をオフにしてください。',
  'share-web-shortcut.limits.row0.body':'最初のブラウザが承認された時点から有効期間が始まります。同じリンクで承認されたすべてのブラウザに、同じ有効期限が適用されます。ブラウザを追加しても期間は延長されません。0 は期間を制限しない設定です。',
  'gallery.find.step3.body':'日付選択を開き、日付を選んで「確認」を押します。「クリア」は選択中の日付を解除し、「確認」はその選択を適用します。上部の X は変更を適用せずに閉じます。サムネイルをタップするとプレビューが開きます。',
 },
 'zh-Hans':{
  'backup-profile.options.row1.body':'显示此选项时，启用它会尝试恢复并重新上传服务器回收站中的文件。若要让文件在服务器上保持删除状态，请关闭此选项。',
  'share-web-shortcut.limits.row0.body':'使用期限从第一个浏览器获批时开始计算。通过同一链接获批的所有浏览器使用同一个到期时间；新增浏览器不会重新计算期限。0 表示不设置使用期限。',
  'gallery.find.step3.body':'打开日期选择窗口，选中日期后点击“确认”。“清除”会清空当前选择，“确认”会应用选择。顶部的 X 会关闭窗口而不应用当前更改。点击缩略图可打开预览。',
  'troubleshooting.symptoms.row2.label':'图库为空',
 },
 'zh-Hant':{
  'backup-profile.options.row1.body':'顯示此選項時，啟用後會嘗試還原並重新上傳伺服器資源回收筒中的檔案。若要讓檔案在伺服器上維持刪除狀態，請關閉此選項。',
  'share-web-shortcut.limits.row0.body':'使用期限從第一個瀏覽器獲准時開始計算。透過同一連結獲准的所有瀏覽器使用相同的到期時間；新增瀏覽器不會重新計算期限。0 表示不設定使用期限。',
  'gallery.find.step3.body':'開啟日期選擇視窗，選取日期後按「確認」。「清除」會清空目前選擇，「確認」會套用選擇。頂端的 X 會關閉視窗而不套用目前變更。點選縮圖可開啟預覽。',
  'troubleshooting.symptoms.row2.label':'圖庫為空',
 },
 'de':{
  'add-user.types.row1.body':'Verwendet ausgewählte Ordner und Dateitypen. Die im Benutzerkonto erlaubten Übertragungsrichtungen bestimmen, welche Richtungen im Client auswählbar sind.',
  'share-web-shortcut.limits.row0.body':'Die Dauer beginnt mit der ersten erfolgreichen Browserfreigabe. Für alle über denselben Link freigegebenen Browser gilt dasselbe Ablaufdatum. Ein weiterer Browser startet keine neue Laufzeit. Bei 0 ist keine zeitliche Begrenzung eingestellt.',
  'gallery.find.step3.body':'Öffnen Sie die Datumsauswahl, wählen Sie die gewünschten Daten und tippen Sie auf Bestätigen. Löschen setzt die aktuelle Auswahl zurück; Bestätigen wendet sie an. Das X schließt das Fenster, ohne die aktuelle Auswahl anzuwenden. Tippen Sie auf ein Vorschaubild, um die Datei zu öffnen.',
 },
 'fr':{'add-user.types.row2.label':'Cloud uniquement'},
 'ru':{
  'backup-profile.options.row1.body':'Если этот параметр доступен и включён, приложение пытается восстановить и повторно загрузить файл из корзины сервера. Отключите параметр, если файл должен оставаться удалённым на сервере.',
 },
 'id':{
  'add-user.types.row2.label':'Cloud saja',
  'backup-profile.options.row1.body':'Jika tersedia, opsi ini mencoba memulihkan dan mengunggah ulang file yang berada di sampah server. Nonaktifkan opsi ini jika Anda ingin file tersebut tetap terhapus di server.',
  'gallery.find.step3.body':'Buka pemilih tanggal, pilih tanggal, lalu tekan Konfirmasi. Hapus mengosongkan pilihan tanggal saat ini; Konfirmasi menerapkan pilihan tersebut. X menutup jendela tanpa menerapkan perubahan. Ketuk gambar mini untuk membuka pratinjau.',
 },
 'hi':{
  'backup-profile.options.row1.body':'यह विकल्प उपलब्ध और चालू होने पर सर्वर के ट्रैश में मौजूद फ़ाइल को बहाल करके दोबारा अपलोड करने का प्रयास करता है। यदि फ़ाइल को सर्वर पर हटाए गए रूप में ही रखना है, तो इस विकल्प को बंद करें।',
  'index.roles.row1.label':'क्लाइंट डिवाइस',
  'add-user.types.row1.body':'चुने गए फ़ोल्डरों और फ़ाइल प्रकारों का उपयोग करता है। उपयोगकर्ता खाते में जिन ट्रांसफ़र दिशाओं की अनुमति है, क्लाइंट में केवल वही दिशाएँ चुनी जा सकती हैं।',
  'add-user.types.row2.label':'केवल क्लाउड',
  'gallery.find.step3.body':'तारीख चुनने वाली विंडो खोलें, तारीखें चुनें और पुष्टि करें दबाएँ। साफ़ करें से मौजूदा चयन हटता है; पुष्टि करें से वह लागू होता है। ऊपर का X बदलाव लागू किए बिना विंडो बंद करता है। पूर्वावलोकन खोलने के लिए थंबनेल पर टैप करें।',
 }
}
for lang,values in overrides.items():
 p=HERE/('content.'+lang+'.json');data=json.loads(p.read_text(encoding='utf-8'));data.update(values)
 p.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
