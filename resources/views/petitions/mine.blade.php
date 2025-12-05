@extends('layouts.public')

@section('title', 'Mis peticiones')

@section('content')

    {{-- SI NO ESTÁ LOGUEADO --}}
    @guest
        <div class="container my-5">
            <div class="text-center py-5">

                <h2 class="fw-bold mb-3">Para ver tus peticiones debes iniciar sesión</h2>

                <p class="text-muted mb-4">
                    Inicia sesión para acceder a tu panel o crea una cuenta nueva si aún no tienes una.
                </p>



            </div>
        </div>
    @endguest


    {{-- SI ESTÁ LOGUEADO --}}
    @auth

        <div class="container my-5">

            {{-- CABECERA --}}
            <div class="d-flex justify-content-between align-items-center mb-4">
                <h1 class="fw-bold">Mis peticiones</h1>

                <a href="{{ route('petitions.create') }}" class="btn btn-danger px-4">
                    Crear petición
                </a>
            </div>

            {{-- SI NO HAY PETICIONES --}}
            @if ($petitions->isEmpty())
                <div class="alert alert-info text-center py-4">
                    Todavía no has creado ninguna petición.
                    <br><br>
                    <a href="{{ route('petitions.create') }}" class="btn btn-danger">
                        Crear mi primera petición
                    </a>
                </div>
            @endif

            {{-- SI HAY PETICIONES --}}
            @if(!$petitions->isEmpty())

                <form action="{{ route('petitions.bulkDelete') }}" method="POST" id="deleteForm">
                    @csrf
                    @method('DELETE')

                    <div id="deleteBar" class="d-none mb-3 text-end">
                        <button type="submit"
                                class="btn btn-danger px-4"
                                onclick="return confirm('¿Eliminar las peticiones seleccionadas?')">
                            Eliminar seleccionadas
                        </button>
                    </div>

                    <div class="row g-4">

                        @foreach ($petitions as $petition)
                            <div class="col-md-4">
                                <div class="card h-100 shadow-sm p-2">

                                    {{-- CHECKBOX --}}
                                    <div class="d-flex justify-content-end">
                                        <input type="checkbox"
                                               class="form-check-input mb-3 petition-check"
                                               name="selected[]"
                                               value="{{ $petition->id }}">
                                    </div>

                                    {{-- IMAGEN --}}
                                    @if($petition->files->first())
                                        <img src="{{ asset('assets/images/petitions/' . $petition->files->first()->file_path) }}"
                                             class="card-img-top rounded mb-2"
                                             style="height: 200px; object-fit: cover;">
                                    @endif

                                    <div class="card-body">

                                        {{-- TÍTULO --}}
                                        <h5 class="fw-bold">{{ $petition->title }}</h5>

                                        {{-- DESCRIPCIÓN --}}
                                        <p class="text-muted">
                                            {{ Str::limit($petition->description, 150) }}
                                        </p>

                                        {{-- DESTINATARIO --}}
                                        @if ($petition->destinatary)
                                            <p class="small text-secondary">
                                                Destinatario: <strong>{{ $petition->destinatary }}</strong>
                                            </p>
                                        @endif

                                        {{-- FIRMAS --}}
                                        <span class="badge bg-secondary">Firmas: {{ $petition->signeds }}</span>

                                        {{-- FECHA SEGURA --}}
                                        <div class="text-muted small mt-2">
                                            {{ $petition->created_at?->format('d/m/Y') ?? 'Sin fecha' }}
                                        </div>

                                        {{-- BOTONES --}}
                                        <div class="d-flex justify-content-end gap-2 mt-3">
                                            <a href="{{ route('petitions.show', $petition->id) }}"
                                               class="btn btn-sm btn-outline-primary">
                                                Ver
                                            </a>

                                            <a href="{{ route('petitions.edit', $petition->id) }}"
                                               class="btn btn-sm btn-outline-secondary">
                                                Editar
                                            </a>
                                        </div>

                                    </div>
                                </div>
                            </div>
                        @endforeach

                    </div>

                    {{-- PAGINACIÓN --}}
                    <div class="d-flex justify-content-center mt-4">
                        {{ $petitions->links() }}
                    </div>

                </form>

            @endif {{-- END if !empty --}}
        </div>

        {{-- SCRIPT --}}
        <script>
            const checkboxes = document.querySelectorAll('.petition-check');
            const deleteBar = document.getElementById('deleteBar');

            checkboxes.forEach(chk => {
                chk.addEventListener('change', () => {
                    const anyChecked = Array.from(checkboxes).some(c => c.checked);
                    anyChecked
                        ? deleteBar.classList.remove('d-none')
                        : deleteBar.classList.add('d-none');
                });
            });
        </script>

    @endauth

@endsection
