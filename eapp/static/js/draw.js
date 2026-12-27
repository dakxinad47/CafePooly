const CHART_COLORS = [
    '#2D4F3E', // xanh matcha đậm
    '#D48C46', // nâu mật ong
    '#4A7C64', // xanh lá dịu
    '#E0B078', // vàng kem
    '#6B9080', // xanh xám nhạt
    '#9C6644', // nâu cà phê
    '#A4C3B2', // xanh mint nhạt
    '#C97A40', // cam đất
    '#3B6E5C',
    '#DDB892',
];

function drawChart(data, labels, title, type = 'pie', canvasId = 'myChart', unit = '') {
    const ctx = document.getElementById(canvasId);
    if (!ctx || !data || data.length === 0) return;

    const colors = data.map((_, i) => CHART_COLORS[i % CHART_COLORS.length]);
    const isPieLike = type === 'pie' || type === 'doughnut';

    const options = {
        responsive: true,
        plugins: {
            legend: {
                position: isPieLike ? 'bottom' : 'top',
            },
            tooltip: {
                callbacks: {
                    label: function (context) {
                        const value = context.raw ?? 0;
                        const formatted = Number(value).toLocaleString('en');
                        return unit ? `${context.label}: ${formatted} ${unit}` : `${context.label}: ${formatted}`;
                    }
                }
            }
        }
    };

    // Chỉ bật trục X/Y cho biểu đồ cột/đường (pie/doughnut không có trục)
    if (!isPieLike) {
        options.scales = {
            y: {
                beginAtZero: true,
                ticks: {
                    callback: value => Number(value).toLocaleString('en')
                }
            }
        };
    }

    return new Chart(ctx, {
        type: type,
        data: {
            labels: labels,
            datasets: [{
                label: title,
                data: data,
                borderWidth: 1,
                borderColor: '#fff',
                backgroundColor: colors,
            }]
        },
        options: options,
    });
}