/*
 * 视频上传区 · 纯函数规则层
 *
 * 不碰 DOM，不联网。浏览器里挂到 window.MediaRules，Node 里 require 直接返回。
 * 阈值来自仓库根 AGENTS.md「解说要有电影感」的交付硬指标：
 *   ≥1080P、码率 ≥15 Mbps、24 fps。时长 180 s 是当前系列规格（参考项），
 *   100 MiB 是 GitHub 单文件推送上限（参考项），不是影片规格。
 */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.MediaRules = factory();
})(typeof globalThis !== 'undefined' ? globalThis : this, function () {
  'use strict';

  var SPEC = {
    minWidth: 1920,
    minHeight: 1080,
    targetFps: 24,
    fpsTolerance: 0.5,
    minBitrateMbps: 15,
    targetDuration: 180,
    durationTolerance: 3,
    pushLimitBytes: 100 * 1024 * 1024,
    aspectRatio: 16 / 9,
    aspectTolerance: 0.02,
  };

  var VIDEO_EXT = /\.(mp4|m4v|mov|webm|mkv|ogv|avi|flv|ts|m2ts|mpg|mpeg|3gp|wmv)$/i;

  function isVideoFile(file) {
    if (!file) return false;
    var type = typeof file.type === 'string' ? file.type : '';
    var name = typeof file.name === 'string' ? file.name : '';
    if (type.indexOf('video/') === 0) return true;
    // 浏览器常给 mkv / m4v 空 MIME，退回到扩展名判断；真正能否解码交给 <video>。
    return VIDEO_EXT.test(name);
  }

  function formatBytes(bytes, digits) {
    if (typeof bytes !== 'number' || !isFinite(bytes) || bytes < 0) return '未知';
    var units = ['B', 'KB', 'MB', 'GB', 'TB'];
    var value = bytes;
    var unit = 0;
    while (value >= 1000 && unit < units.length - 1) { value /= 1000; unit += 1; }
    if (unit === 0) return Math.round(value) + ' B';
    var places = typeof digits === 'number' ? digits : (value >= 100 ? 0 : value >= 10 ? 1 : 2);
    return value.toFixed(places) + ' ' + units[unit];
  }

  function formatDuration(seconds) {
    if (typeof seconds !== 'number' || !isFinite(seconds) || seconds < 0) return '未知';
    var ms = Math.round(seconds * 1000);
    var h = Math.floor(ms / 3600000);
    var m = Math.floor((ms % 3600000) / 60000);
    var s = Math.floor((ms % 60000) / 1000);
    var milli = ms % 1000;
    function pad(n, size) { return String(n).padStart(size || 2, '0'); }
    var tail = pad(s) + '.' + pad(milli, 3);
    return h > 0 ? h + ':' + pad(m) + ':' + tail : m + ':' + tail;
  }

  function formatFps(fps) {
    if (typeof fps !== 'number' || !isFinite(fps) || fps <= 0) return '未实测';
    var rounded = Math.round(fps * 1000) / 1000;
    var text = Math.abs(rounded - Math.round(rounded)) < 0.001
      ? String(Math.round(rounded))
      : rounded.toFixed(3).replace(/0+$/, '');
    return text + ' fps';
  }

  function snapFps(fps) {
    if (typeof fps !== 'number' || !isFinite(fps) || fps <= 0) return null;
    // 23.976 与 24 只差 0.024，必须由近到远匹配，否则实测 23.99 会被吸到 23.976
    // 而交付规格是 24 fps（±0.5，两种都算过，但显示要贴合实测）。
    var common = [24, 23.976, 30, 29.97, 25, 60, 59.94, 50, 48];
    var best = null, bestDist = Infinity;
    for (var i = 0; i < common.length; i += 1) {
      var dist = Math.abs(fps - common[i]);
      if (dist < bestDist) { best = common[i]; bestDist = dist; }
    }
    if (bestDist <= 0.6) return best;
    return Math.round(fps * 100) / 100;
  }

  function formatMbps(mbps) {
    if (typeof mbps !== 'number' || !isFinite(mbps) || mbps <= 0) return '未知';
    var places = mbps >= 100 ? 0 : mbps >= 10 ? 1 : 2;
    return mbps.toFixed(places) + ' Mbps';
  }

  function estimateMbps(bytes, seconds) {
    if (typeof bytes !== 'number' || typeof seconds !== 'number') return null;
    if (!isFinite(bytes) || !isFinite(seconds) || bytes <= 0 || seconds <= 0) return null;
    return (bytes * 8) / seconds / 1000000;
  }

  function check(id, label, value, requirement, status, note, reference) {
    return {
      id: id, label: label, value: value, requirement: requirement,
      status: status, note: note || '', reference: !!reference,
    };
  }

  /**
   * 对照交付硬指标。
   * meta: { fileSize, duration, width, height, fps, fpsSource, hasAudio }
   * 返回固定顺序的检查项数组；每个 status ∈ pass / warn / fail / unknown。
   */
  function assess(meta) {
    meta = meta || {};
    var width = numberOrNull(meta.width);
    var height = numberOrNull(meta.height);
    var duration = numberOrNull(meta.duration);
    var fps = numberOrNull(meta.fps);
    var fileSize = numberOrNull(meta.fileSize);
    var checks = [];

    // 1) 分辨率
    if (!width || !height) {
      checks.push(check('resolution', '分辨率', '未知', '≥ 1920 × 1080', 'unknown',
        '浏览器没有读到画面尺寸，可能是封装不受支持。'));
    } else if (width < SPEC.minWidth || height < SPEC.minHeight) {
      var vertical = width < height;
      checks.push(check('resolution', '分辨率', width + ' × ' + height, '≥ 1920 × 1080', 'fail',
        vertical
          ? '这是竖版画面；系列成片为 1920 × 1080 横版。'
          : '低于 1080P 交付线，导出时检查渲染分辨率。'));
    } else {
      var ratio = width / height;
      var near16x9 = Math.abs(ratio - SPEC.aspectRatio) <= SPEC.aspectTolerance;
      checks.push(check('resolution', '分辨率', width + ' × ' + height, '≥ 1920 × 1080',
        near16x9 ? 'pass' : 'warn',
        near16x9 ? '达到 1080P 横版规格。' : '尺寸达标，但不是 16:9 横版，发布前确认画幅。'));
    }

    // 2) 帧率
    if (!fps) {
      checks.push(check('fps', '帧率', '未实测', '24 fps（±0.5）', 'unknown',
        '浏览器不直接提供帧率；点「实测帧率」用解码计数器测量，或用 ffprobe 查看。'));
    } else if (Math.abs(fps - SPEC.targetFps) <= SPEC.fpsTolerance) {
      checks.push(check('fps', '帧率', formatFps(fps), '24 fps（±0.5）', 'pass',
        '符合系列 24 fps 规格。'));
    } else {
      checks.push(check('fps', '帧率', formatFps(fps), '24 fps（±0.5）', 'fail',
        '非 24 fps（30/25/60 很常见），交付前按 24 fps 重渲或转码。'));
    }

    // 3) 码率（估算，含音轨，所以是下限偏保守的估算）
    var mbps = estimateMbps(fileSize, duration);
    if (mbps == null) {
      checks.push(check('bitrate', '码率（估算）', '未知', '≥ 15 Mbps', 'unknown',
        '需要文件大小和时长才能估算。'));
    } else if (mbps < SPEC.minBitrateMbps) {
      checks.push(check('bitrate', '码率（估算）', formatMbps(mbps), '≥ 15 Mbps', 'fail',
        '按「文件大小 ÷ 时长」估算（含音轨，视频轨只会更低）。实测母版 mean 约 −23.3 dB / 2.64 Mbps 就是这个坑。'));
    } else {
      checks.push(check('bitrate', '码率（估算）', formatMbps(mbps), '≥ 15 Mbps', 'pass',
        '估算值包含音轨；严格结论以 ffprobe / verify_master.py 为准。'));
    }

    // 4) 音轨
    if (meta.hasAudio === true) {
      checks.push(check('audio', '音轨', '有', '必须有旁白音轨', 'pass', '浏览器检测到音频轨。'));
    } else if (meta.hasAudio === false) {
      checks.push(check('audio', '音轨', '未检测到', '必须有旁白音轨', 'fail',
        '这是无声成片。确认导出时带上了旁白混音。'));
    } else {
      checks.push(check('audio', '音轨', '无法判断', '必须有旁白音轨', 'unknown',
        '这个浏览器不暴露音轨信息；播放一段再实测，或用 ffprobe 确认。'));
    }

    // 5) 时长（参考项，当前系列 180 s）
    if (!duration) {
      checks.push(check('duration', '时长', '未知', '约 180 s（参考）', 'unknown',
        '未读到时长的封装（常见于未收尾的 WebM 录制）。', true));
    } else if (Math.abs(duration - SPEC.targetDuration) <= SPEC.durationTolerance) {
      checks.push(check('duration', '时长', formatDuration(duration), '约 180 s（参考）', 'pass',
        '符合当前系列三分钟规格。', true));
    } else {
      checks.push(check('duration', '时长', formatDuration(duration), '约 180 s（参考）', 'warn',
        '不是 180 s 左右；如果是别的片长，忽略这一项。', true));
    }

    // 6) 体积（参考项，GitHub 单文件上限）
    if (!fileSize) {
      checks.push(check('size', '体积', '未知', '≤ 100 MiB（参考）', 'unknown',
        '没有拿到文件大小。', true));
    } else if (fileSize > SPEC.pushLimitBytes) {
      checks.push(check('size', '体积', formatBytes(fileSize), '≤ 100 MiB（参考）', 'warn',
        '超过 GitHub 单文件推送上限，release 资产请走 RELEASE_UPLOAD_REQUEST 或压缩。', true));
    } else {
      checks.push(check('size', '体积', formatBytes(fileSize), '≤ 100 MiB（参考）', 'pass',
        '在 GitHub 单文件推送上限内。', true));
    }

    return checks;
  }

  function numberOrNull(value) {
    return typeof value === 'number' && isFinite(value) && value > 0 ? value : null;
  }

  function summarize(checks) {
    var counts = { pass: 0, warn: 0, fail: 0, unknown: 0 };
    (checks || []).forEach(function (item) {
      if (counts[item.status] != null) counts[item.status] += 1;
    });
    var verdict;
    if (counts.fail > 0) verdict = 'blocked';
    else if (counts.warn > 0) verdict = 'warn';
    else if (counts.pass > 0) verdict = 'ready';
    else verdict = 'idle';
    return { counts: counts, verdict: verdict };
  }

  var STATUS_ICON = { pass: '✅', warn: '⚠️', fail: '❌', unknown: '❓' };
  var STATUS_TEXT = { pass: '通过', warn: '留意', fail: '未达标', unknown: '待确认' };

  function statusIcon(status) { return STATUS_ICON[status] || '❓'; }
  function statusText(status) { return STATUS_TEXT[status] || '待确认'; }

  /** 生成 Markdown 预检报告（含免责声明）。 */
  function buildReport(meta, checks, reportedAt) {
    meta = meta || {};
    checks = checks || [];
    var summary = summarize(checks);
    var lines = [];
    lines.push('# 视频预检报告');
    lines.push('');
    lines.push('- 文件：' + (meta.fileName || '未命名视频'));
    lines.push('- 大小：' + formatBytes(meta.fileSize) +
      (typeof meta.fileSize === 'number' ? '（' + meta.fileSize.toLocaleString('en-US') + ' B）' : ''));
    lines.push('- 检测时间：' + (reportedAt || new Date().toLocaleString('zh-CN', { hour12: false })));
    lines.push('- 检测方式：浏览器本地读取元数据，文件未上传');
    lines.push('');
    lines.push('## 实测参数');
    lines.push('');
    lines.push('| 项目 | 实测 |');
    lines.push('| --- | --- |');
    lines.push('| 时长 | ' + formatDuration(meta.duration) + ' |');
    lines.push('| 分辨率 | ' + (meta.width && meta.height ? meta.width + ' × ' + meta.height : '未知') + ' |');
    lines.push('| 帧率 | ' + formatFps(meta.fps) + (meta.fps ? '（' + (meta.fpsSource === 'measured' ? '实测' : '报告') + '）' : '') + ' |');
    lines.push('| 码率（估算，含音轨） | ' + formatMbps(estimateMbps(meta.fileSize, meta.duration)) + ' |');
    lines.push('| 音轨 | ' + (meta.hasAudio === true ? '有' : meta.hasAudio === false ? '未检测到' : '无法判断') + ' |');
    lines.push('');
    lines.push('## 对照交付硬指标');
    lines.push('');
    lines.push('| 项目 | 实测 | 要求 | 结果 | 说明 |');
    lines.push('| --- | --- | --- | --- | --- |');
    checks.forEach(function (item) {
      lines.push('| ' + item.label + ' | ' + item.value + ' | ' + item.requirement + ' | ' +
        statusIcon(item.status) + ' ' + statusText(item.status) + ' | ' + (item.note || '') + ' |');
    });
    lines.push('');
    lines.push('## 结论');
    lines.push('');
    lines.push(statusIcon(summary.verdict === 'blocked' ? 'fail' : summary.verdict === 'warn' ? 'warn' : 'pass') + ' ' +
      countsLine(summary.counts));
    var failing = checks.filter(function (item) { return item.status === 'fail'; });
    if (failing.length) {
      lines.push('');
      lines.push('未达标：' + failing.map(function (item) { return item.label + '（实测 ' + item.value + '，要求 ' + item.requirement + '）'; }).join('；'));
    }
    lines.push('');
    lines.push('> 预检只读取浏览器能拿到的信息，不能替代 `verify_master.py` 的容器 / 时长 / 字幕校验，也不能替代 ASR 听检和人工抽帧复核。');
    lines.push('');
    return lines.join('\n');
  }

  function countsLine(counts) {
    return counts.pass + ' 项通过 · ' + counts.warn + ' 项提示 · ' + counts.fail + ' 项未达标' +
      (counts.unknown ? ' · ' + counts.unknown + ' 项待确认' : '');
  }

  /** 一段可粘贴的纯文本摘要。 */
  function plainSummary(meta, checks) {
    meta = meta || {};
    checks = checks || [];
    var summary = summarize(checks);
    var parts = [
      '【视频预检】' + (meta.fileName || '未命名视频'),
      [
        formatDuration(meta.duration),
        meta.width && meta.height ? meta.width + '×' + meta.height : '分辨率未知',
        formatFps(meta.fps),
        '码率估算 ' + formatMbps(estimateMbps(meta.fileSize, meta.duration)),
        meta.hasAudio === true ? '有音轨' : meta.hasAudio === false ? '无音轨' : '音轨待确认',
      ].join(' · '),
      countsLine(summary.counts),
    ];
    var failing = checks.filter(function (item) { return item.status === 'fail'; });
    if (failing.length) {
      parts.push('未达标：' + failing.map(function (item) { return item.label + '（' + item.value + '）'; }).join('、'));
    }
    parts.push('预检仅供参考，正式交付须跑 verify_master.py 并人工复核。');
    return parts.join('\n');
  }

  return {
    SPEC: SPEC,
    isVideoFile: isVideoFile,
    formatBytes: formatBytes,
    formatDuration: formatDuration,
    formatFps: formatFps,
    snapFps: snapFps,
    formatMbps: formatMbps,
    estimateMbps: estimateMbps,
    assess: assess,
    summarize: summarize,
    statusIcon: statusIcon,
    statusText: statusText,
    buildReport: buildReport,
    plainSummary: plainSummary,
  };
});
