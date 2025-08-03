# BlendShape Loader for Blender

Unity から出力した BlendShape データを Blender に適用するアドオンです。

## 📋 機能

- **JSONファイル読み込み**: Unity から出力した JSON ファイルを読み込み
- **クリップボード読み込み**: Unity から直接コピーした JSON データを読み込み
- **選択メッシュ対応**: アウトライナーで選択したメッシュのみに適用
- **再読み込み機能**: 最後に読み込んだファイルを再度適用
- **シェイプキーリセット**: 選択したメッシュのシェイプキーを 0 にリセット

## 🔧 インストール方法

### 方法1: ファイルからインストール（推奨）

1. Blender を起動
2. `Edit` → `Preferences` → `Add-ons` を開く
3. `Install...` ボタンをクリック
4. BlendShape-Lloader.pyファイルを選択
5. アドオンリストで "BlendShape Loader" を有効化

### 方法2: 手動インストール

1. `blender-plugin.py` ファイルを Blender のアドオンフォルダにコピー
   - Windows: `%APPDATA%\Blender Foundation\Blender\[version]\scripts\addons\`
   - macOS: `~/Library/Application Support/Blender/[version]/scripts/addons/`
   - Linux: `~/.config/blender/[version]/scripts/addons/`
2. Blender を再起動
3. `Edit` → `Preferences` → `Add-ons` で "BlendShape Loader" を有効化

## 📖 使用方法

1. **Unity でブレンドシェイプ値を JSON で出力**
2. **Blender でメッシュをインポート**
3. **アウトライナーで対象メッシュを選択**
4. **3D Viewport のサイドバー（N キー）で "BlendShape" タブを開く**
5. **ファイルまたはクリップボードから読み込み**

### ファイル読み込み
- `Select JSON File` ボタンでファイルを選択
- `Reload` ボタンで最後のファイルを再読み込み

### クリップボード読み込み
- Unity で JSON をコピー
- `Load from Clipboard` ボタンで適用
- ※再読み込み機能は利用不可

### リセット
- `Reset Shape Keys` ボタンで選択メッシュのシェイプキーを 0 にリセット

## ⚙️ 動作環境

- **Blender**: 2.80 以降
- **Python**: Blender 内蔵版
- **対応OS**: Windows, macOS, Linux

## 📝 JSON データ形式

Unity から出力される JSON は以下の形式に対応：

```json
{
  "rootObjectName": "Character",
  "meshDataList": [
    {
      "objectName": "Face",
      "objectPath": "Character/Head/Face",
      "blendShapes": [
        {
          "name": "Eye_Blink_L",
          "weight": 75.5
        }
      ]
    }
  ]
}
```

## 🐛 トラブルシューティング

### よくある問題

1. **"Please select mesh objects" エラー**
   - アウトライナーでメッシュオブジェクトを選択してください

2. **"Shape key not found" メッセージ**
   - Unity と Blender でシェイプキー名が一致しているか確認

3. **"Object not found" メッセージ**
   - オブジェクト名が Unity と Blender で一致しているか確認

### デバッグ情報

アドオンの動作詳細は Blender のコンソール（`Window` → `Toggle System Console`）で確認できます。

## 📄 ライセンス

MIT License

## 🤝 サポート

問題や要望がある場合は、開発者にお問い合わせください。