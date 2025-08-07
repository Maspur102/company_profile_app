document.addEventListener('DOMContentLoaded', () => {
    // Menangani klik pada tombol like
    document.querySelectorAll('.like-button').forEach(button => {
        button.addEventListener('click', async (event) => {
            event.preventDefault(); // Mencegah form default behavior

            const photoId = event.currentTarget.dataset.photoId;
            const likesCountElement = event.currentTarget.querySelector('.likes-count');
            const iconElement = event.currentTarget.querySelector('svg');

            try {
                // Mengirim request ke server
                const response = await fetch(`/like/${photoId}`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                });

                if (response.ok) {
                    const data = await response.json();
                    
                    // Memperbarui tampilan secara langsung
                    likesCountElement.textContent = data.likes;

                    if (data.is_liked) {
                        iconElement.classList.remove('text-white');
                        iconElement.classList.add('text-red-500');
                    } else {
                        iconElement.classList.remove('text-red-500');
                        iconElement.classList.add('text-white');
                    }
                } else {
                    console.error('Gagal mengirim like:', response.statusText);
                }
            } catch (error) {
                console.error('Terjadi kesalahan:', error);
            }
        });
    });
});