<section class="p-4 bg-white rounded ">

    <header class="mb-4">
        <h2 class="fw-bold fs-4 text-dark">
            Información del perfil
        </h2>
        <p class="text-muted">
            Actualiza los datos de tu cuenta y tu correo electrónico.
        </p>
    </header>

    {{-- Form para reenviar verificación --}}
    <form id="send-verification" method="post" action="{{ route('verification.send') }}">
        @csrf
    </form>

    <form method="POST" action="{{ route('profile.update') }}" enctype="multipart/form-data" class="mt-3">
        @csrf
        @method('PATCH')

        {{-- Nombre --}}
        <div class="mb-3">
            <label for="name" class="form-label fw-semibold">Nombre</label>
            <input type="text"
                   name="name"
                   id="name"
                   class="form-control"
                   value="{{ old('name', $user->name) }}"
                   required>
            @error('name')
            <div class="text-danger small mt-1">{{ $message }}</div>
            @enderror
        </div>

        {{-- Email --}}
        <div class="mb-3">
            <label for="email" class="form-label fw-semibold">Correo electrónico</label>
            <input type="email"
                   name="email"
                   id="email"
                   class="form-control"
                   value="{{ old('email', $user->email) }}"
                   required>

            @error('email')
            <div class="text-danger small mt-1">{{ $message }}</div>
            @enderror

            @if ($user instanceof \Illuminate\Contracts\Auth\MustVerifyEmail && ! $user->hasVerifiedEmail())
                <div class="mt-2">
                    <p class="text-dark small">
                        Tu correo electrónico no está verificado.

                        <button form="send-verification"
                                class="btn btn-link p-0 small">
                            Reenviar correo de verificación
                        </button>
                    </p>

                    @if (session('status') === 'verification-link-sent')
                        <p class="text-success small">
                            Se ha enviado un nuevo enlace de verificación.
                        </p>
                    @endif
                </div>
            @endif
        </div>

        {{-- Foto de perfil --}}
        <div class="mb-4">
            <label for="avatar" class="form-label fw-semibold">Foto de perfil</label>

            <input type="file" name="avatar" id="avatar" class="form-control">

            @if (Auth::user()->avatar)
                <img src="{{ asset('assets/images/users/' . Auth::user()->avatar) }}"
                     class="mt-3 rounded-circle shadow"
                     style="width: 90px; height: 90px; object-fit: cover;">
            @endif

            @error('avatar')
            <div class="text-danger small mt-1">{{ $message }}</div>
            @enderror
        </div>

        {{-- Botón Guardar --}}
        <div class="d-flex align-items-center gap-3 mt-4">
            <button type="submit" class="btn btn-danger px-4 py-2">
                Guardar cambios
            </button>

            @if (session('status') === 'profile-updated')
                <span class="text-success small">
                    Guardado correctamente.
                </span>
            @endif
        </div>

    </form>

</section>
