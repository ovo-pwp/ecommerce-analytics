  // 图5: 瀑布图（高价值 → 挽留 金额递减）
  const c5 = echarts.init(document.getElementById('chart-waterfall'));
  const wfNames = ['高价值', '发展', '保持', '一般', '挽留'];
  const wfValues = [24714, 8302, 21457, 12777, 1534];
  const assists = [];
  let cum = 0;
  wfValues.forEach((v, i) => {
    if (i === 0) { assists.push(0); cum = v; }
    else { assists.push(cum - v); cum = v; }
  });
  c5.setOption({
    tooltip: { trigger: 'axis', formatter: p => `${p[0].name}<br/>人均消费: ¥${p[0].value.toLocaleString()}` },
    grid: { left: 60, right: 30, bottom: 30, top: 16 },
    xAxis: { type: 'category', data: wfNames, axisLabel: { fontSize: 11 } },
    yAxis: { type: 'value', name: '人均消费 ¥', nameTextStyle: { fontSize: 11 }, axisLabel: { fontSize: 10, formatter: v => v >= 10000 ? (v/10000)+'万' : v } },
    series: [
      { type: 'bar', stack: 'wf', data: assists, barWidth: 32, itemStyle: { color: 'transparent' }, emphasis: { itemStyle: { color: 'transparent' } } },
      { type: 'bar', stack: 'wf', data: wfValues, barWidth: 32,
        itemStyle: { color: p => SEG_COLORS[wfNames[p.dataIndex]], borderRadius: [6,6,0,0] },
        label: { show: true, position: 'top', fontSize: 11, fontWeight: 'bold', formatter: p => `¥${p.value.toLocaleString()}` }
      }
    ]
  });