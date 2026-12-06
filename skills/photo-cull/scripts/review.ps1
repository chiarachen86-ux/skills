param([Parameter(Mandatory)][string]$Manifest)

$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Windows.Forms, System.Drawing, Microsoft.VisualBasic
$plan = Get-Content -LiteralPath $Manifest -Raw -Encoding UTF8 | ConvertFrom-Json
$root = Get-Item -LiteralPath $plan.root
if (!$root.PSIsContainer) { throw '原片目录无效。' }
$prefix = $root.FullName.TrimEnd('\') + '\'
$seen = [Collections.Generic.HashSet[string]]::new([StringComparer]::OrdinalIgnoreCase)
$entries = foreach ($item in $plan.items) {
    $path = [IO.Path]::GetFullPath([IO.Path]::Combine($prefix, $item.file))
    if (!$path.StartsWith($prefix, [StringComparison]::OrdinalIgnoreCase) -or !$seen.Add($path)) {
        throw "文件越界或重复：$path"
    }
    $file = Get-Item -LiteralPath $path
    for ($node = $file; $null -ne $node; $node = if ($node -is [IO.FileInfo]) { $node.Directory } else { $node.Parent }) {
        if ($node.Attributes -band [IO.FileAttributes]::ReparsePoint) { throw "不支持链接路径：$path" }
    }
    if ($file.PSIsContainer) { throw "应为照片文件：$path" }
    [pscustomobject]@{ Item=$item; File=$file; Length=$file.Length; Modified=$file.LastWriteTimeUtc; Check=$null }
}

function Read-Photo([string]$Path, [int]$Size) {
    $source = [Drawing.Image]::FromFile($Path)
    try {
        if ($source.PropertyIdList -contains 274) {
            $orientation = [BitConverter]::ToUInt16($source.GetPropertyItem(274).Value, 0)
            $rotation = @{2=4; 3=2; 4=6; 5=5; 6=1; 7=7; 8=3}[[int]$orientation]
            if ($null -ne $rotation) { $source.RotateFlip([Drawing.RotateFlipType]$rotation) }
        }
        $scale = [Math]::Min(1, $Size / [Math]::Max($source.Width, $source.Height))
        return [Drawing.Bitmap]::new($source, [Math]::Max(1,[int]($source.Width*$scale)), [Math]::Max(1,[int]($source.Height*$scale)))
    } finally { $source.Dispose() }
}

$form = [Windows.Forms.Form]::new()
$form.Text = '挑片预览'
$form.Size = [Drawing.Size]::new(1120,820)
$form.StartPosition = 'CenterScreen'
$scroll = [Windows.Forms.Panel]::new()
$scroll.Dock = 'Fill'
$scroll.AutoScroll = $true
$stack = [Windows.Forms.FlowLayoutPanel]::new()
$stack.Dock = 'Top'
$stack.AutoSize = $true
$stack.FlowDirection = 'TopDown'
$stack.WrapContents = $false
$scroll.Controls.Add($stack)
$form.Controls.Add($scroll)

$confirm = [Windows.Forms.Button]::new()
$confirm.Text = '检查并确认'
$confirm.Dock = 'Bottom'
$confirm.Height = 44
$form.Controls.Add($confirm)

foreach ($group in ($entries | Group-Object { $_.Item.group })) {
    $heading = [Windows.Forms.Label]::new()
    $heading.AutoSize = $true
    $heading.Text = $group.Name
    $stack.Controls.Add($heading)
    $row = [Windows.Forms.FlowLayoutPanel]::new()
    $row.Width = 1020
    $row.AutoSize = $true
    $stack.Controls.Add($row)
    foreach ($entry in $group.Group) {
        $card = [Windows.Forms.Panel]::new()
        $card.Size = [Drawing.Size]::new(244,280)
        $row.Controls.Add($card)
        $check = [Windows.Forms.CheckBox]::new()
        $check.Text = '移入回收站'
        $check.Dock = 'Bottom'
        $check.Checked = $entry.Item.remove -eq $true
        $entry.Check = $check
        $label = [Windows.Forms.Label]::new()
        $label.Height = 64
        $label.Dock = 'Bottom'
        $label.Text = "$($entry.Item.file)`n$($entry.Item.reason)"
        $photo = [Windows.Forms.PictureBox]::new()
        $photo.Dock = 'Fill'
        $photo.SizeMode = 'Zoom'
        $photo.Cursor = [Windows.Forms.Cursors]::Hand
        $photo.Tag = if ($entry.Item.preview) { $entry.Item.preview } else { $entry.File.FullName }
        try { $photo.Image = Read-Photo $photo.Tag 280 }
        catch {
            $label.Text += "`n预览失败"
            $check.Checked = $false
            $check.Enabled = $false
        }
        $photo.Add_Click({
            param($sender, $eventArgs)
            $detail = [Windows.Forms.Form]::new()
            $detail.Text = [IO.Path]::GetFileName($sender.Tag)
            $detail.WindowState = 'Maximized'
            $large = [Windows.Forms.PictureBox]::new()
            $large.Dock = 'Fill'
            $large.SizeMode = 'Zoom'
            try {
                $large.Image = Read-Photo $sender.Tag 2400
                $detail.Controls.Add($large)
                [void]$detail.ShowDialog($form)
            } catch {
                [void][Windows.Forms.MessageBox]::Show($form, $_.Exception.Message, '无法放大照片')
            } finally {
                if ($large.Image) { $large.Image.Dispose() }
                $detail.Dispose()
            }
        })
        $card.Controls.AddRange(@($photo,$label,$check))
    }
}

$confirm.Add_Click({
    $selected = @($entries | Where-Object { $_.Check.Checked -and $_.Check.Enabled })
    if (!$selected.Count) {
        [void][Windows.Forms.MessageBox]::Show($form, '当前没有勾选照片。', '挑片预览')
        return
    }
    $answer = [Windows.Forms.MessageBox]::Show($form, "将已勾选的 $($selected.Count) 张原片移入回收站？", '确认删除', 'YesNo', 'Warning', 'Button2')
    if ($answer -ne 'Yes') { return }
    $errors = foreach ($entry in $selected) {
        try {
            $current = Get-Item -LiteralPath $entry.File.FullName
            if ($current.Length -ne $entry.Length -or $current.LastWriteTimeUtc -ne $entry.Modified) {
                throw '照片已变化，请重新预览。'
            }
            [Microsoft.VisualBasic.FileIO.FileSystem]::DeleteFile($current.FullName, 'OnlyErrorDialogs', 'SendToRecycleBin', 'ThrowException')
            $entry.Check.Checked = $false
            $entry.Check.Enabled = $false
            $entry.Check.Text = '已移入回收站'
        } catch { "$($entry.Item.file)：$($_.Exception.Message)" }
    }
    $message = "已移入回收站 $($selected.Count - @($errors).Count) 张。"
    if ($errors) { $message += "`n`n" + ($errors -join "`n") }
    [void][Windows.Forms.MessageBox]::Show($form, $message, '处理结果')
})

try { [void]$form.ShowDialog() }
finally {
    foreach ($row in $stack.Controls) {
        foreach ($card in $row.Controls) {
            foreach ($control in $card.Controls) {
                if ($control -is [Windows.Forms.PictureBox] -and $control.Image) { $control.Image.Dispose() }
            }
        }
    }
    $form.Dispose()
}
